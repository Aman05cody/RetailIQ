"""Optional seed orders using the same checkout/status logic as the real app.
Requires private DEMO_CUSTOMER_EMAIL and DEMO_ADMIN_EMAIL to have been provisioned.
Only runs when SEED_DEMO_ORDERS=1; no real payment or delivery.
"""
import os
from sqlalchemy import select
from db import *
from main import add_addr,set_cart,checkout,transition,Address,Quantity,Checkout,engine
def seed_orders():
    if os.getenv("SEED_DEMO_ORDERS")!="1":return
    with engine.connect() as c:
        customer=c.execute(select(users.c.id,users.c.role).where(users.c.email==os.environ["DEMO_CUSTOMER_EMAIL"].lower(),users.c.role=="customer")).mappings().first()
        admin=c.execute(select(users.c.id,users.c.role).where(users.c.email==os.environ["DEMO_ADMIN_EMAIL"].lower(),users.c.role=="admin")).mappings().first()
        if not customer or not admin:raise RuntimeError("Provision demo customer and admin before seed orders")
        if c.scalar(select(orders.c.id).where(orders.c.user_id==customer["id"],orders.c.idempotency_key=="seed-demo-order-1")):return
        ids=c.scalars(select(products.c.id).where(products.c.active==True,products.c.stock>=2).order_by(products.c.id).limit(2)).all()
        if len(ids)<2:raise RuntimeError("Insufficient catalog for seeding")
    a=add_addr(Address(label="Demo location",line="Fictional Demo Street",city="Demo city",postal="00000"),customer)
    for index,pid in enumerate(ids,1):
        set_cart(pid,Quantity(quantity=1),customer)
        placed=checkout(Checkout(address_id=a["id"]),f"seed-demo-order-{index}",customer)
        if index==1:
            with engine.begin() as c:
                for status in ("confirmed","shipped","delivered"):transition(c,placed["id"],status,admin,True)
if __name__=="__main__":seed_orders()
