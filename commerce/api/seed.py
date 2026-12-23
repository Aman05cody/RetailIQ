"""Seed only synthetic catalog. Optional credentials come from environment; never hardcoded."""
import os
from sqlalchemy import select,insert,func
from argon2 import PasswordHasher
from db import *
def seed():
    engine=engine_for(); ph=PasswordHasher(time_cost=2,memory_cost=19456,parallelism=1)
    with engine.begin() as c:
        for role in ("admin","customer"):
            em=os.getenv(f"DEMO_{role.upper()}_EMAIL"); pw=os.getenv(f"DEMO_{role.upper()}_PASSWORD")
            if em or pw:
                if not em or not pw or len(pw)<12:raise RuntimeError("Both demo account fields required; password >=12 characters")
                if not c.scalar(select(users.c.id).where(users.c.email==em.lower())):
                    c.execute(insert(users).values(email=em.lower(),name=f"Demo {role.title()}",password_hash=ph.hash(pw),role=role))
        if c.scalar(select(func.count()).select_from(products)):return
        names=["Audio & Tech","Bags & Travel","Home & Living","Everyday"]
        ids={n:c.scalar(insert(categories).values(name=n).returning(categories.c.id)) for n in names}
        specs=[
          ("Studio Wireless Headphones",names[0],"/assets/headphones.webp",899900,18,"Balanced sound, cushioned earcups and a clean charcoal finish."),
          ("Trail Everyday Backpack",names[1],"/assets/backpack.webp",429900,32,"Structured everyday carry with practical compartments."),
          ("Arc Desk Lamp",names[2],"/assets/lamp.webp",349900,12,"Soft, focused lighting and a timeless sculptural silhouette."),
          ("Tide Insulated Tumbler",names[3],"/assets/tumbler.webp",129900,46,"A minimal reusable travel cup for everyday routines."),
          ("Studio Headphones Lite",names[0],"/assets/headphones.webp",549900,4,"A compact audio companion for work and travel."),
          ("Trail Compact Daypack",names[1],"/assets/backpack.webp",299900,24,"Lightweight demo daypack with flexible storage."),
          ("Arc Reading Lamp",names[2],"/assets/lamp.webp",269900,3,"A simple lamp for quiet reading corners."),
          ("Tide Travel Cup Mini",names[3],"/assets/tumbler.webp",99900,20,"Compact insulated cup with a comfortable grip."),
          ("Studio Headphones Pro",names[0],"/assets/headphones.webp",1199900,7,"Premium demo headphones for a focused workspace."),
          ("Trail Weekender Backpack",names[1],"/assets/backpack.webp",599900,9,"Roomy weekend carry with a restrained design."),
          ("Arc Ambient Lamp",names[2],"/assets/lamp.webp",399900,0,"A clean demo accent lamp for a restful evening."),
          ("Tide Tumbler Plus",names[3],"/assets/tumbler.webp",169900,15,"Generous reusable cup for longer days.")
        ]
        for name,cat,img,price,qty,description in specs:
            c.execute(insert(products).values(name=name,category_id=ids[cat],image=img,price_cents=price,stock=qty,description=description))
if __name__=="__main__":seed()
