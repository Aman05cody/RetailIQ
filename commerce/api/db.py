"""Operational database only. Never point DATABASE_URL at an Olist or other app DB."""
import os
from sqlalchemy import *
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

def database_url():
    value=os.environ.get("DATABASE_URL")
    if not value: raise RuntimeError("Set an isolated operational DATABASE_URL")
    if value.startswith("postgres://"): value=value.replace("postgres://","postgresql+psycopg://",1)
    if value.startswith("postgresql://"): value=value.replace("postgresql://","postgresql+psycopg://",1)
    if make_url(value).get_backend_name()!="postgresql": raise RuntimeError("PostgreSQL required")
    return value

def engine_for():
    return create_engine(database_url(),pool_pre_ping=True,pool_size=5,max_overflow=2,
                         pool_timeout=12,connect_args={"connect_timeout":12})
m=MetaData()
def table(name,*cols): return Table("commerce_"+name,m,*cols)
def idcol(): return Column("id",Integer,primary_key=True)
def now(): return Column("created_at",DateTime(timezone=True),server_default=func.now(),nullable=False)
def fk(name,target,**kw): return Column(name,Integer,ForeignKey("commerce_"+target+".id"),nullable=False,**kw)
users=table("users",idcol(),Column("email",String(254),unique=True,nullable=False),Column("name",String(100),nullable=False),Column("password_hash",Text,nullable=False),Column("role",String(10),nullable=False,server_default="customer"),now(),CheckConstraint("role IN ('customer','admin')"))
sessions=table("sessions",Column("digest",String(64),primary_key=True),fk("user_id","users",index=True),Column("expires_at",DateTime(timezone=True),nullable=False,index=True))
categories=table("categories",idcol(),Column("name",String(80),nullable=False,unique=True))
products=table("products",idcol(),fk("category_id","categories",index=True),Column("name",String(100),nullable=False),Column("description",Text,nullable=False),Column("image",String(250),nullable=False),Column("price_cents",Integer,nullable=False),Column("stock",Integer,nullable=False,server_default="0"),Column("active",Boolean,nullable=False,server_default=true()),now(),CheckConstraint("price_cents > 0 AND stock >= 0"))
addresses=table("addresses",idcol(),fk("user_id","users",index=True),Column("label",String(80),nullable=False),Column("line",String(200),nullable=False),Column("city",String(100),nullable=False),Column("postal",String(20),nullable=False))
cart=table("cart",Column("user_id",Integer,ForeignKey("commerce_users.id"),primary_key=True),Column("product_id",Integer,ForeignKey("commerce_products.id"),primary_key=True),Column("quantity",Integer,nullable=False),CheckConstraint("quantity BETWEEN 1 AND 99"))
wishlist=table("wishlist",Column("user_id",Integer,ForeignKey("commerce_users.id"),primary_key=True),Column("product_id",Integer,ForeignKey("commerce_products.id"),primary_key=True))
orders=table("orders",idcol(),fk("user_id","users",index=True),Column("idempotency_key",String(80),nullable=False),Column("status",String(20),nullable=False,server_default="placed",index=True),Column("total_cents",BigInteger,nullable=False),Column("shipping_snapshot",JSON,nullable=False),Column("payment",String(20),nullable=False),now(),UniqueConstraint("user_id","idempotency_key"),CheckConstraint("total_cents >= 0"),CheckConstraint("status IN ('placed','confirmed','shipped','delivered','cancelled')"))
items=table("items",idcol(),fk("order_id","orders",index=True),fk("product_id","products",index=True),Column("name",String(100),nullable=False),Column("unit_cents",Integer,nullable=False),Column("quantity",Integer,nullable=False),CheckConstraint("quantity > 0 AND unit_cents > 0"))
events=table("events",idcol(),fk("order_id","orders",index=True),Column("status",String(20),nullable=False),now())
movements=table("movements",idcol(),fk("product_id","products",index=True),fk("actor_id","users"),Column("delta",Integer,nullable=False),Column("reason",String(100),nullable=False),now())
