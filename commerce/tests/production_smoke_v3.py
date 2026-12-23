"""Opt-in public demo API acceptance; creates ONE fictional customer and one cancelled demo order. Never run against real commerce. No private admin credentials."""
import os,ssl
import httpx,secrets,uuid,json,time
if os.getenv("CONFIRM_PRODUCTION_QA")!="yes": raise SystemExit("Set CONFIRM_PRODUCTION_QA=yes only if authorized to create isolated synthetic production records.")
BASE="https://retailiq-commerce-api.onrender.com"
email="retailiq-v3-acceptance-"+secrets.token_hex(5)+"@example.test"
password=secrets.token_urlsafe(24)
checks=[];order_id=None;token=None;product=None
with httpx.Client(base_url=BASE,timeout=65,proxy=os.getenv("HTTPS_PROXY") or None,trust_env=False,verify=ssl.create_default_context(),headers={"Origin":"https://retail-iq-smoky.vercel.app"}) as c:
 def call(method,path,body=None,token=None,key=None,expected=200):
  headers={}
  if token:headers["Authorization"]="Bearer "+token
  if key:headers["Idempotency-Key"]=key
  r=c.request(method,path,headers=headers,**({"json":body} if body is not None else {}))
  if r.status_code!=expected:raise RuntimeError(f"{method} {path}: expected {expected}, got {r.status_code}")
  return r.json()
 try:
  assert call("GET","/health")["status"]=="ok";checks.append("health")
  catalog=call("GET","/products?available=true&limit=48")
  product=max(catalog["items"],key=lambda p:p["stock"]);pid=product["id"];qty=product["stock"];assert qty>2
  assert call("GET",f"/products/{pid}")["id"]==pid;checks.append("live catalog and details")
  reg=call("POST","/auth/register",{"name":"RetailIQ V3 Synthetic QA","email":email,"password":password},expected=201);token=reg["token"];assert reg["user"]["role"]=="customer";checks.append("registration")
  assert call("GET","/account",token=token)["role"]=="customer"
  call("GET","/admin/metrics",token=token,expected=403);checks.append("customer cannot access admin")
  call("PUT",f"/wishlist/{pid}",token=token)
  call("PUT",f"/cart/{pid}",{"quantity":1},token)
  addr=call("POST","/addresses",{"label":"Synthetic QA","line":"Fictional demonstration street","city":"Demo City","postal":"00000"},token,expected=201)
  call("POST","/auth/logout",token=token)
  token=call("POST","/auth/login",{"email":email,"password":password})["token"]
  assert any(p["id"]==pid for p in call("GET","/wishlist",token=token));assert call("GET","/cart",token=token)["items"][0]["quantity"]==1;assert any(a["id"]==addr["id"] for a in call("GET","/addresses",token=token));checks.append("login/logout and database-backed bag, wishlist, address persistence")
  key=str(uuid.uuid4())
  result=call("POST","/checkout",{"address_id":addr["id"]},token,key,expected=201);order_id=result["id"];assert result["total_cents"]==product["price_cents"]
  checks.append("simulated checkout, server price")
  again=call("POST","/checkout",{"address_id":addr["id"]},token,key,expected=201)
  assert again["id"]==order_id;checks.append("duplicate checkout replay same order")
  assert any(o["id"]==order_id for o in call("GET","/orders",token=token))
  assert call("GET",f"/orders/{order_id}",token=token)["id"]==order_id;checks.append("order history and detail")
  stock_after=call("GET",f"/products/{pid}")["stock"]
  assert stock_after==qty-1;checks.append("stock decreased by one")
  cancelled=call("POST",f"/orders/{order_id}/cancel",token=token)
  assert cancelled["status"]=="cancelled";checks.append("cancelled test order")
  restored=call("GET",f"/products/{pid}")["stock"];assert restored==qty;checks.append("stock restored")
  call("DELETE",f"/wishlist/{pid}",token=token);call("POST","/auth/logout",token=token);token=None
  print(json.dumps({"status":"PASS","checks":checks,"qa_order_id":order_id,"stock_before":qty,"stock_after_checkout":stock_after,"stock_after_cancel":restored,"scope":"production API only; synthetic customer, fictional address and cancelled QA order retained; no private credentials recorded"},indent=2))
 except Exception as e:
  # If any stage fails after checkout, best effort cancel this specific test order; do not touch unrelated records.
  if order_id and token:
   try: c.post(f"/orders/{order_id}/cancel",headers={"Authorization":"Bearer "+token})
   except:pass
  print(json.dumps({"status":"FAILED","completed":checks,"error":str(e),"qa_order_id":order_id},indent=2));raise SystemExit(1)
