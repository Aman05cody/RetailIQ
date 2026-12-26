"""API integration: real PostgreSQL if TEST_DATABASE_URL set; otherwise isolated SQLite.
Never run against any existing app database. Fixture allocates and drops commerce tables.
"""
import os, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pytest
from sqlalchemy import create_engine, event, insert, select, func
from fastapi.testclient import TestClient
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"api"))
import db
url=os.getenv("TEST_DATABASE_URL")
if url:
    assert os.getenv("CONFIRM_DISPOSABLE_TEST_DB")=="yes", "Use a disposable isolated database only"
    os.environ["DATABASE_URL"]=url
    eng=db.engine_for()
else:
    temp=tempfile.TemporaryDirectory()
    eng=create_engine("sqlite:///"+temp.name+"/test.sqlite",connect_args={"check_same_thread":False})
    @event.listens_for(eng,"connect")
    def sqlite_fk(conn,_):
        conn.execute("PRAGMA foreign_keys=ON")
    db.engine_for=lambda:eng
import main
C=TestClient(main.app)
def req(method,path,token=None,body=None,key=None):
    h={}
    if token:h["Authorization"]="Bearer "+token
    if key:h["Idempotency-Key"]=key
    return C.request(method,path,headers=h,json=body)
def ok(method,path,token=None,body=None,key=None,status=200):
    r=req(method,path,token,body,key)
    assert r.status_code==status,(r.status_code,r.text,path)
    return r.json()
@pytest.fixture(scope="module",autouse=True)
def database():
    db.m.create_all(eng)
    yield
    db.m.drop_all(eng)
def register(email):
    return ok("POST","/auth/register",body={"email":email,"password":"Fictional_test_234","name":"Demo Person"},status=201)["token"]
@pytest.fixture(scope="module")
def setup():
    u=register("customer@example.test");other=register("other@example.test")
    with eng.begin() as c:
        c.execute(insert(db.users).values(email="admin@example.test",name="Admin",password_hash=main.ph.hash("Admin_test_12345"),role="admin"))
    a=ok("POST","/auth/login",body={"email":"admin@example.test","password":"Admin_test_12345"})["token"]
    cat=ok("POST","/admin/categories",a,{"name":"Test category"},status=201)
    product={"name":"Demo Headphones","description":"Synthetic product fixture","price_cents":25000,"category_id":cat["id"],"image":"/assets/headphones.webp","stock":5}
    p=ok("POST","/admin/products",a,product,status=201)
    return u,other,a,p,product
def test_auth(setup):
    u,other,a,p,body=setup
    assert ok("GET","/account",u)["role"]=="customer"
    assert req("POST","/auth/login",body={"email":"customer@example.test","password":"wrongpassword"}).status_code==401
    assert req("GET","/admin/products",u).status_code==403
    assert req("GET","/cart",a).status_code==403
    assert req("POST","/auth/register",body={"email":"customer@example.test","password":"Fictional_test_234","name":"Demo Person"}).status_code==409
    token=ok("POST","/auth/login",body={"email":"customer@example.test","password":"Fictional_test_234"})["token"]
    ok("POST","/auth/logout",token)
    assert req("GET","/account",token).status_code==401
def test_catalog_and_product_crud(setup):
    u,other,a,p,body=setup
    assert ok("GET","/products?q=Headphones&available=true&limit=1")["total"]==1
    assert ok("GET","/products?q=missing")["total"]==0
    assert ok("GET","/products?min_price=30000")["total"]==0
    assert ok("GET","/products?page=2&limit=1")["items"]==[]
    assert req("GET","/products?sort=bad").status_code==422
    p2=ok("POST","/admin/products",a,{**body,"name":"Archive fixture"},status=201)
    p2=ok("PATCH",f"/admin/products/{p2['id']}",a,{**body,"price_cents":40000,"name":"Edited fixture"})
    assert p2["price_cents"]==40000
    ok("DELETE",f"/admin/products/{p2['id']}",a)
    assert req("GET",f"/products/{p2['id']}").status_code==404
def address(u):
    return ok("POST","/addresses",u,{"label":"Demo","line":"Fictional street","city":"Demo city","postal":"00000"},status=201)["id"]
def test_cart_wishlist_checkout_and_cancel(setup):
    u,other,a,p,body=setup;pid=p["id"]
    aid=address(u);assert req("DELETE",f"/addresses/{aid}",other).status_code==404
    assert req("PUT",f"/cart/{pid}",u,{"quantity":99}).status_code==409
    assert req("PUT",f"/cart/{pid}",u,{"quantity":-1}).status_code==422
    ok("PUT",f"/wishlist/{pid}",u);assert len(ok("GET","/wishlist",u))==1
    ok("DELETE",f"/wishlist/{pid}",u)
    ok("PUT",f"/cart/{pid}",u,{"quantity":2})
    assert ok("GET","/cart",u)["total_cents"]==50000
    # Price changed server-side after cart creation; client cannot dictate checkout price.
    ok("PATCH",f"/admin/products/{pid}",a,{**body,"price_cents":26000})
    assert req("POST","/checkout",other,{"address_id":aid},"foreign-key").status_code==404
    o=ok("POST","/checkout",u,{"address_id":aid,"total_cents":1},"retry-123",status=201)
    assert o["total_cents"]==52000
    assert ok("POST","/checkout",u,{"address_id":aid},"retry-123",status=201)["id"]==o["id"]
    assert ok("GET","/products/"+str(pid))["stock"]==3
    assert req("GET",f"/orders/{o['id']}",other).status_code==404
    assert req("POST",f"/orders/{o['id']}/cancel",other).status_code==404
    assert ok("GET","/cart",u)["items"]==[]
    ok("POST",f"/orders/{o['id']}/cancel",u)
    assert ok("GET",f"/products/{pid}")["stock"]==5
    assert req("POST",f"/orders/{o['id']}/cancel",u).status_code==409
def test_order_status_and_reporting(setup):
    u,other,a,p,body=setup;pid=p["id"];aid=address(other)
    ok("PUT",f"/cart/{pid}",other,{"quantity":1})
    o=ok("POST","/checkout",other,{"address_id":aid},"valid-456",status=201);oid=o["id"]
    assert req("PATCH",f"/admin/orders/{oid}",u,{"status":"confirmed"}).status_code==403
    assert req("PATCH",f"/admin/orders/{oid}",a,{"status":"delivered"}).status_code==409
    for st in ("confirmed","shipped","delivered"):assert ok("PATCH",f"/admin/orders/{oid}",a,{"status":st})["status"]==st
    assert req("POST",f"/orders/{oid}/cancel",other).status_code==409
    m=ok("GET","/admin/metrics",a)
    assert m["orders"]==1 and m["booked_cents"]==26000 and m["delivered_cents"]==26000
    assert len(ok("GET","/admin/inventory",a))>=4
    assert len(ok("GET","/admin/customers",a))==2
    assert req("GET","/admin/export",a).status_code==200
def test_stock_adjustment(setup):
    u,other,a,p,body=setup;pid=p["id"]
    assert req("POST",f"/admin/products/{pid}/stock",a,{"delta":-100,"reason":"test"}).status_code==409
    assert ok("POST",f"/admin/products/{pid}/stock",a,{"delta":3,"reason":"restock"})["stock"]==7
@pytest.mark.skipif(not url,reason="Requires actual PostgreSQL row locking; SQLite does not prove concurrency")
def test_concurrent_checkout(setup):
    u,other,a,p,body=setup
    one=ok("POST","/admin/products",a,{**body,"stock":1,"name":"Concurrency fixture"},status=201)
    pid=one["id"];aid1=address(u);aid2=address(other)
    for token in (u,other):ok("PUT",f"/cart/{pid}",token,{"quantity":1})
    with ThreadPoolExecutor(2) as pool:
        codes=list(pool.map(lambda args:req("POST","/checkout",args[0],{"address_id":args[1]},args[2]).status_code,[(u,aid1,"concurrent1"),(other,aid2,"concurrent2")]))
    assert sorted(codes)==[201,409]
    assert ok("GET",f"/products/{pid}")["stock"]==0

def test_session_expiry_and_timing(setup):
    from datetime import datetime,timedelta,timezone
    from sqlalchemy import update
    u,other,a,p,body=setup
    t=ok("POST","/auth/login",body={"email":"customer@example.test","password":"Fictional_test_234"})["token"]
    resp=req("GET","/account",t)
    assert resp.status_code==200 and "db_acquire;dur=" in resp.headers["Server-Timing"]
    with eng.begin() as c:
        c.execute(update(db.sessions).where(db.sessions.c.digest==main.digest(t)).values(expires_at=datetime.now(timezone.utc)-timedelta(seconds=1)))
    assert req("GET","/account",t).status_code==401
    assert req("GET","/account",u).status_code==200
    assert req("GET","/admin/metrics",u).status_code==403
    # A reload validates the same opaque token without extending its expiry.
    assert req("GET","/account",u).status_code==200

def test_catalog_total_and_timing(setup):
    r=req("GET","/products?limit=1")
    assert r.status_code==200 and r.json()["total"]>=1
    assert "_total" not in r.json()["items"][0]
    assert "db_sql;dur=" in r.headers["Server-Timing"]
    beyond=req("GET","/products?page=100&limit=1").json()
    assert beyond["total"]==r.json()["total"] and beyond["items"]==[]

def test_available_filter_excludes_zero_stock(setup):
    u,other,a,p,body=setup
    sold=ok("POST","/admin/products",a,{**body,"stock":0,"name":"Sold out filter fixture"},status=201)
    stocked=ok("POST","/admin/products",a,{**body,"stock":2,"name":"In stock filter fixture"},status=201)
    all_rows=ok("GET","/products?q=filter fixture")
    available_rows=ok("GET","/products?q=filter fixture&available=true")
    assert set(r["id"] for r in all_rows["items"])=={sold["id"],stocked["id"]}
    assert available_rows["total"]==1
    assert [r["id"] for r in available_rows["items"]]==[stocked["id"]]
