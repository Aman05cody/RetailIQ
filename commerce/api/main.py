import os, secrets, hashlib, time, csv, io, re
from datetime import datetime, timedelta, timezone
from collections import defaultdict,deque
from threading import Lock
from fastapi import FastAPI, Depends, HTTPException, Request, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import *
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
def upsert(c,table):
    # SQLite is used exclusively by isolated test harness; production rejects it.
    return (pg_insert if c.dialect.name=='postgresql' else sqlite_insert)(table)
from sqlalchemy.exc import IntegrityError, OperationalError, TimeoutError as PoolTimeout
from contextvars import ContextVar
from contextlib import contextmanager
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError,InvalidHashError
from db import *
app=FastAPI(title="RetailIQ Commerce API",version="1.0.1")
origins=os.getenv("CORS_ORIGINS","http://localhost:3000,http://127.0.0.1:3000").split(",")
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=["GET","POST","PATCH","PUT","DELETE"],allow_headers=["Authorization","Content-Type","Idempotency-Key"],expose_headers=["Server-Timing"])
engine=engine_for()
# Request-scoped measurement: connection acquisition (includes pool wait/pre-ping)
# and SQL cursor execution. No credentials, query text, or account data are logged.
timings=ContextVar("retailiq_timings",default=None)
@event.listens_for(engine,"before_cursor_execute")
def before_sql(conn,cursor,statement,parameters,context,executemany):
    context._riq_query_start=time.perf_counter()
@event.listens_for(engine,"after_cursor_execute")
def after_sql(conn,cursor,statement,parameters,context,executemany):
    sample=timings.get()
    if sample is not None:sample["sql"]+=(time.perf_counter()-context._riq_query_start)*1000
@contextmanager
def db_connection(write=False):
    started=time.perf_counter()
    with (engine.begin() if write else engine.connect()) as c:
        sample=timings.get()
        if sample is not None:sample["acquire"]+=(time.perf_counter()-started)*1000
        yield c
@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeout)
async def unavailable(request,exc):
    # Never replay writes with unknown outcomes. Checkout retries use its same key.
    return JSONResponse({"detail":"Database temporarily unavailable. Please retry."},status_code=503,headers={"Retry-After":"3"})

ph=PasswordHasher(time_cost=2,memory_cost=19456,parallelism=1)
dummy_hash=ph.hash(secrets.token_urlsafe(32))
limits=defaultdict(deque); mutex=Lock()
@app.middleware("http")
async def protect(request:Request,call_next):
    if request.url.path in ("/auth/login","/auth/register"):
        key=(request.client.host if request.client else "unknown",request.url.path)
        with mutex:
            stamp=time.monotonic()
            if len(limits)>10000:
                for k in list(limits):
                    if not limits[k] or stamp-limits[k][-1]>60: del limits[k]
                if len(limits)>10000: return JSONResponse({"detail":"Rate limited"},429)
            q=limits[key]
            while q and stamp-q[0]>60:q.popleft()
            if len(q)>=20:return JSONResponse({"detail":"Rate limited"},429)
            q.append(stamp)
    sample={"acquire":0.0,"sql":0.0};scope=timings.set(sample);started=time.perf_counter()
    try:
        response=await call_next(request)
        response.headers["Cache-Control"]="no-store"
        response.headers["X-Content-Type-Options"]="nosniff"
        response.headers["Server-Timing"]=f'app;dur={(time.perf_counter()-started)*1000:.1f}, db_acquire;dur={sample["acquire"]:.1f}, db_sql;dur={sample["sql"]:.1f}'
        return response
    finally:timings.reset(scope)
def out(row):return dict(row._mapping) if row is not None else None
def rows(c,q):return [out(r) for r in c.execute(q)]
def one(c,q):return out(c.execute(q).first())
def require(row):
    if not row:raise HTTPException(404,"Not found")
    return row
def conflict(message):raise HTTPException(409,message)
def digest(token):return hashlib.sha256(token.encode()).hexdigest()
def auth(authorization:str=Header(default="")):
    if not authorization.startswith("Bearer "):raise HTTPException(401,"Sign in required")
    token=authorization[7:]
    if len(token)>256:raise HTTPException(401,"Invalid session")
    with db_connection() as c:
        user=one(c,select(users.c.id,users.c.email,users.c.name,users.c.role).join(sessions,sessions.c.user_id==users.c.id).where(sessions.c.digest==digest(token),sessions.c.expires_at>func.now()))
    if not user:raise HTTPException(401,"Session expired")
    return user
def admin(u=Depends(auth)):
    if u["role"]!="admin":raise HTTPException(403,"Admin required")
    return u
def customer(u=Depends(auth)):
    if u["role"]!="customer":raise HTTPException(403,"Customer required")
    return u
def lock_user(c,u):c.execute(select(users.c.id).where(users.c.id==u).with_for_update()).first()
def login_token(c,u):
    token=secrets.token_urlsafe(32)
    c.execute(delete(sessions).where(sessions.c.expires_at<=func.now()))
    c.execute(insert(sessions).values(digest=digest(token),user_id=u["id"],expires_at=datetime.now(timezone.utc)+timedelta(hours=8)))
    return {"token":token,"user":{k:u[k] for k in ("id","email","name","role")}}
class Login(BaseModel):
    email:str=Field(min_length=5,max_length=254)
    password:str=Field(min_length=8,max_length=128)
class Register(Login):
    name:str=Field(min_length=2,max_length=100)
def email(v):
    v=v.strip().lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",v):raise HTTPException(422,"Invalid email")
    return v
@app.get("/health")
def health():
    with db_connection() as c:c.execute(select(literal(1)))
    return {"status":"ok","data":"synthetic operational demo"}
@app.post("/auth/register",status_code=201)
def register(body:Register):
    try:
        hashed=ph.hash(body.password)
        with db_connection(write=True) as c:
            u=one(c,insert(users).values(email=email(body.email),name=body.name,password_hash=hashed,role="customer").returning(users))
            return login_token(c,u)
    except IntegrityError:conflict("Email already registered")
@app.post("/auth/login")
def login(body:Login):
    with db_connection(write=True) as c:
        u=one(c,select(users).where(users.c.email==email(body.email)))
        try: valid=ph.verify(u["password_hash"] if u else dummy_hash,body.password)
        except (VerifyMismatchError,InvalidHashError):valid=False
        if not u or not valid:raise HTTPException(401,"Invalid email or password")
        return login_token(c,u)
@app.post("/auth/logout")
def logout(authorization:str=Header(default="")):
    if authorization.startswith("Bearer "):
        with db_connection(write=True) as c:c.execute(delete(sessions).where(sessions.c.digest==digest(authorization[7:])))
    return {"ok":True}
@app.get("/account")
def account(u=Depends(auth)):return u
class Profile(BaseModel):name:str=Field(min_length=2,max_length=100)
@app.patch("/account")
def profile(body:Profile,u=Depends(auth)):
    with db_connection(write=True) as c:c.execute(update(users).where(users.c.id==u["id"]).values(name=body.name))
    return {**u,"name":body.name}
@app.get("/categories")
def cats():
    with db_connection() as c:return rows(c,select(categories).order_by(categories.c.name))
@app.get("/products")
def catalog(q:str=Query("",max_length=100),category:int|None=None,available:bool=False,min_price:int=Query(0,ge=0),max_price:int=Query(100000000,ge=0),sort:str="newest",page:int=Query(1,ge=1),limit:int=Query(12,ge=1,le=48)):
    sold=select(items.c.product_id,func.sum(items.c.quantity).label("sold")).join(orders,orders.c.id==items.c.order_id).where(orders.c.status!="cancelled").group_by(items.c.product_id).subquery()
    cond=[products.c.active==True,products.c.price_cents.between(min_price,max_price)]
    if q:cond.append(products.c.name.icontains(q,autoescape=True)|products.c.description.icontains(q,autoescape=True))
    if category:cond.append(products.c.category_id==category)
    if available:cond.append(products.c.stock>0)
    order={"newest":products.c.id.desc(),"price_asc":products.c.price_cents.asc(),"price_desc":products.c.price_cents.desc(),"popular":func.coalesce(sold.c.sold,0).desc()}.get(sort)
    if order is None:raise HTTPException(422,"Invalid sort")
    with db_connection() as c:
        data=rows(c,select(products,categories.c.name.label("category"),func.coalesce(sold.c.sold,0).label("sold"),func.count().over().label("_total")).join(categories).outerjoin(sold,sold.c.product_id==products.c.id).where(*cond).order_by(order,products.c.id).offset((page-1)*limit).limit(limit))
        total=data[0]["_total"] if data else (0 if page==1 else c.scalar(select(func.count()).select_from(products).where(*cond)))
        for row in data:row.pop("_total")
    return {"items":data,"total":total,"page":page,"limit":limit}
@app.get("/products/{pid}")
def product(pid:int):
    with db_connection() as c:return require(one(c,select(products,categories.c.name.label("category")).join(categories).where(products.c.id==pid,products.c.active==True)))
class Quantity(BaseModel):quantity:int=Field(ge=0,le=99)
def cart_data(c,uid):
    data=rows(c,select(products,cart.c.quantity).join(cart,cart.c.product_id==products.c.id).where(cart.c.user_id==uid).order_by(products.c.id))
    return {"items":data,"total_cents":sum(x["price_cents"]*x["quantity"] for x in data)}
@app.get("/cart")
def get_cart(u=Depends(customer)):
    with db_connection() as c:return cart_data(c,u["id"])
@app.put("/cart/{pid}")
def set_cart(pid:int,body:Quantity,u=Depends(customer)):
    with db_connection(write=True) as c:
        lock_user(c,u["id"])
        if body.quantity:
            p=require(one(c,select(products).where(products.c.id==pid,products.c.active==True)))
            if body.quantity>p["stock"]:conflict("Insufficient stock")
            c.execute(upsert(c,cart).values(user_id=u["id"],product_id=pid,quantity=body.quantity).on_conflict_do_update(index_elements=[cart.c.user_id,cart.c.product_id],set_={"quantity":body.quantity}))
        else:c.execute(delete(cart).where(cart.c.user_id==u["id"],cart.c.product_id==pid))
        return cart_data(c,u["id"])
@app.get("/wishlist")
def get_wish(u=Depends(customer)):
    with db_connection() as c:return rows(c,select(products).join(wishlist,wishlist.c.product_id==products.c.id).where(wishlist.c.user_id==u["id"],products.c.active==True))
@app.put("/wishlist/{pid}")
def add_wish(pid:int,u=Depends(customer)):
    with db_connection(write=True) as c:
        require(one(c,select(products.c.id).where(products.c.id==pid,products.c.active==True)))
        c.execute(upsert(c,wishlist).values(user_id=u["id"],product_id=pid).on_conflict_do_nothing())
    return {"ok":True}
@app.delete("/wishlist/{pid}")
def del_wish(pid:int,u=Depends(customer)):
    with db_connection(write=True) as c:c.execute(delete(wishlist).where(wishlist.c.user_id==u["id"],wishlist.c.product_id==pid))
    return {"ok":True}
class Address(BaseModel):
    label:str=Field(min_length=1,max_length=80)
    line:str=Field(min_length=3,max_length=200)
    city:str=Field(min_length=2,max_length=100)
    postal:str=Field(min_length=3,max_length=20)
@app.get("/addresses")
def list_addr(u=Depends(customer)):
    with db_connection() as c:return rows(c,select(addresses).where(addresses.c.user_id==u["id"]))
@app.post("/addresses",status_code=201)
def add_addr(body:Address,u=Depends(customer)):
    with db_connection(write=True) as c:return one(c,insert(addresses).values(user_id=u["id"],**body.model_dump()).returning(addresses))
@app.patch("/addresses/{aid}")
def edit_addr(aid:int,body:Address,u=Depends(customer)):
    with db_connection(write=True) as c:return require(one(c,update(addresses).where(addresses.c.id==aid,addresses.c.user_id==u["id"]).values(**body.model_dump()).returning(addresses)))
@app.delete("/addresses/{aid}")
def del_addr(aid:int,u=Depends(customer)):
    with db_connection(write=True) as c:require(one(c,delete(addresses).where(addresses.c.id==aid,addresses.c.user_id==u["id"]).returning(addresses.c.id)))
    return {"ok":True}
class Checkout(BaseModel):address_id:int=Field(gt=0)
def order_detail(c,oid,uid=None):
    cond=[orders.c.id==oid]
    if uid is not None:cond.append(orders.c.user_id==uid)
    result=require(one(c,select(orders).where(*cond)))
    result["items"]=rows(c,select(items).where(items.c.order_id==oid))
    result["timeline"]=rows(c,select(events).where(events.c.order_id==oid).order_by(events.c.id))
    return result
@app.post("/checkout",status_code=201)
def checkout(body:Checkout,key:str=Header(alias="Idempotency-Key",min_length=8,max_length=80),u=Depends(customer)):
    uid=u["id"]
    with db_connection(write=True) as c:
        lock_user(c,uid)
        prior=one(c,select(orders.c.id).where(orders.c.user_id==uid,orders.c.idempotency_key==key))
        if prior:return order_detail(c,prior["id"],uid)
        addr=require(one(c,select(addresses).where(addresses.c.id==body.address_id,addresses.c.user_id==uid)))
        lines=cart_data(c,uid)["items"]
        if not lines:conflict("Cart is empty")
        # Stable UPDATE order takes row locks and validates stock atomically.
        # If any SKU fails, the transaction rolls back every prior deduction.
        actual=[]
        for line in lines:
            qty=line["quantity"]
            p=one(c,update(products).where(products.c.id==line["id"],products.c.active==True,products.c.stock>=qty).values(stock=products.c.stock-qty).returning(products))
            if p is None:conflict(f"Stock changed: {line['name']}")
            actual.append((p,qty))
        order=one(c,insert(orders).values(user_id=uid,idempotency_key=key,total_cents=sum(p["price_cents"]*q for p,q in actual),shipping_snapshot={k:addr[k] for k in ("label","line","city","postal")},payment="demo_cod").returning(orders))
        oid=order["id"]
        # Batched INSERTs and RETURNING avoid re-reading the newly written order.
        order["items"]=rows(c,insert(items).values([{"order_id":oid,"product_id":p["id"],"name":p["name"],"unit_cents":p["price_cents"],"quantity":q} for p,q in actual]).returning(items))
        c.execute(insert(movements).values([{"product_id":p["id"],"actor_id":uid,"delta":-q,"reason":f"order {oid}"} for p,q in actual]))
        order["timeline"]=rows(c,insert(events).values(order_id=oid,status="placed").returning(events))
        c.execute(delete(cart).where(cart.c.user_id==uid))
        return order
@app.get("/orders")
def my_orders(u=Depends(customer)):
    with db_connection() as c:return rows(c,select(orders.c.id,orders.c.status,orders.c.total_cents,orders.c.created_at).where(orders.c.user_id==u["id"]).order_by(orders.c.id.desc()))
@app.get("/orders/{oid}")
def my_order(oid:int,u=Depends(customer)):
    with db_connection() as c:return order_detail(c,oid,u["id"])
TRANSITIONS={"placed":{"confirmed","cancelled"},"confirmed":{"shipped","cancelled"},"shipped":{"delivered"},"delivered":set(),"cancelled":set()}
def transition(c,oid,status,u,is_admin=False):
    conditions=[orders.c.id==oid]
    if not is_admin:conditions.append(orders.c.user_id==u["id"])
    o=require(one(c,select(orders).where(*conditions).with_for_update()))
    if status not in TRANSITIONS[o["status"]] or (not is_admin and status!="cancelled"):conflict("Invalid status transition")
    if status=="cancelled":
        for i in rows(c,select(items).where(items.c.order_id==oid).order_by(items.c.product_id)):
            c.execute(update(products).where(products.c.id==i["product_id"]).values(stock=products.c.stock+i["quantity"]))
            c.execute(insert(movements).values(product_id=i["product_id"],actor_id=u["id"],delta=i["quantity"],reason=f"cancel {oid}"))
    c.execute(update(orders).where(orders.c.id==oid).values(status=status))
    c.execute(insert(events).values(order_id=oid,status=status))
    return order_detail(c,oid)
@app.post("/orders/{oid}/cancel")
def cancel(oid:int,u=Depends(customer)):
    with db_connection(write=True) as c:return transition(c,oid,"cancelled",u)
class Category(BaseModel):name:str=Field(min_length=2,max_length=80)
@app.post("/admin/categories",status_code=201)
def add_cat(body:Category,u=Depends(admin)):
    try:
        with db_connection(write=True) as c:return one(c,insert(categories).values(name=body.name).returning(categories))
    except IntegrityError:conflict("Category exists")
@app.patch("/admin/categories/{cid}")
def edit_cat(cid:int,body:Category,u=Depends(admin)):
    try:
        with db_connection(write=True) as c:return require(one(c,update(categories).where(categories.c.id==cid).values(name=body.name).returning(categories)))
    except IntegrityError:conflict("Category exists")
class Product(BaseModel):
    category_id:int=Field(gt=0)
    name:str=Field(min_length=2,max_length=100)
    description:str=Field(min_length=5,max_length=2000)
    price_cents:int=Field(gt=0,le=100000000)
    image:str=Field(pattern=r"^/assets/[a-z0-9-]+\.webp$")
    active:bool=True
class NewProduct(Product):stock:int=Field(ge=0,le=1000000)
@app.get("/admin/products")
def admin_products(u=Depends(admin)):
    with db_connection() as c:return rows(c,select(products).order_by(products.c.id.desc()))
@app.post("/admin/products",status_code=201)
def add_product(body:NewProduct,u=Depends(admin)):
    with db_connection(write=True) as c:
        require(one(c,select(categories).where(categories.c.id==body.category_id)))
        p=one(c,insert(products).values(**body.model_dump()).returning(products))
        if p["stock"]:c.execute(insert(movements).values(product_id=p["id"],actor_id=u["id"],delta=p["stock"],reason="initial stock"))
        return p
@app.patch("/admin/products/{pid}")
def edit_product(pid:int,body:Product,u=Depends(admin)):
    with db_connection(write=True) as c:
        require(one(c,select(categories).where(categories.c.id==body.category_id)))
        return require(one(c,update(products).where(products.c.id==pid).values(**body.model_dump()).returning(products)))
@app.delete("/admin/products/{pid}")
def archive(pid:int,u=Depends(admin)):
    with db_connection(write=True) as c:return require(one(c,update(products).where(products.c.id==pid).values(active=False).returning(products)))
class Stock(BaseModel):delta:int=Field(ge=-1000000,le=1000000);reason:str=Field(min_length=3,max_length=100)
@app.post("/admin/products/{pid}/stock")
def stock(pid:int,body:Stock,u=Depends(admin)):
    with db_connection(write=True) as c:
        p=require(one(c,select(products).where(products.c.id==pid).with_for_update()))
        if p["stock"]+body.delta<0:conflict("Stock cannot be negative")
        result=one(c,update(products).where(products.c.id==pid).values(stock=products.c.stock+body.delta).returning(products))
        c.execute(insert(movements).values(product_id=pid,actor_id=u["id"],delta=body.delta,reason=body.reason))
        return result
class Status(BaseModel):status:str
@app.get("/admin/orders")
def admin_orders(status:str|None=None,u=Depends(admin)):
    with db_connection() as c:return rows(c,select(orders.c.id,orders.c.user_id,orders.c.total_cents,orders.c.status,orders.c.created_at).where(*([orders.c.status==status] if status else [])).order_by(orders.c.id.desc()).limit(500))
@app.get("/admin/orders/{oid}")
def admin_order(oid:int,u=Depends(admin)):
    with db_connection() as c:return order_detail(c,oid)
@app.patch("/admin/orders/{oid}")
def admin_status(oid:int,body:Status,u=Depends(admin)):
    with db_connection(write=True) as c:return transition(c,oid,body.status,u,True)
@app.get("/admin/customers")
def customers(u=Depends(admin)):
    with db_connection() as c:return rows(c,select(users.c.id,users.c.created_at,func.count(orders.c.id).label("orders")).outerjoin(orders,orders.c.user_id==users.c.id).where(users.c.role=="customer").group_by(users.c.id).order_by(users.c.id).limit(500))
@app.get("/admin/inventory")
def inventory(u=Depends(admin)):
    with db_connection() as c:return rows(c,select(movements).order_by(movements.c.id.desc()).limit(500))
@app.get("/admin/metrics")
def metrics(u=Depends(admin)):
    with db_connection() as c:
        active=orders.c.status!="cancelled"
        total=one(c,select(func.count(orders.c.id).label("orders"),func.coalesce(func.sum(orders.c.total_cents),0).label("booked_cents"),func.count(distinct(orders.c.user_id)).label("customers"),func.coalesce(func.sum(case((orders.c.status=="delivered",orders.c.total_cents),else_=0)),0).label("delivered_cents")).where(active))
        total["low_stock"]=rows(c,select(products.c.id,products.c.name,products.c.stock).where(products.c.active==True,products.c.stock<=5).order_by(products.c.stock))
        total["by_product"]=rows(c,select(items.c.name,func.sum(items.c.quantity).label("units"),func.sum(items.c.quantity*cast(items.c.unit_cents,BigInteger)).label("cents")).join(orders).where(active).group_by(items.c.name).order_by(text("cents DESC")))
        total["by_category"]=rows(c,select(categories.c.name,func.sum(items.c.quantity*cast(items.c.unit_cents,BigInteger)).label("cents")).join(products,products.c.category_id==categories.c.id).join(items,items.c.product_id==products.c.id).join(orders,orders.c.id==items.c.order_id).where(active).group_by(categories.c.name))
        total["trend"]=rows(c,select(func.date(orders.c.created_at).label("date"),func.count().label("orders"),func.count(distinct(orders.c.user_id)).label("customers"),func.sum(orders.c.total_cents).label("cents")).where(active).group_by(func.date(orders.c.created_at)).order_by(func.date(orders.c.created_at)))
        return total
@app.get("/admin/export")
def export(u=Depends(admin)):
    with db_connection() as c:data=rows(c,select(orders.c.id,orders.c.status,orders.c.total_cents,orders.c.created_at).order_by(orders.c.id))
    stream=io.StringIO(); w=csv.DictWriter(stream,fieldnames=["id","status","total_cents","created_at"]);w.writeheader();w.writerows(data)
    return StreamingResponse(iter([stream.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=retailiq-orders.csv"})
