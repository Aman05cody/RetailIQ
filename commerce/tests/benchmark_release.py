"""Opt-in synthetic production run, no credentials stored. Orders are cancelled immediately."""
import ssl,httpx,time,secrets,statistics,json,sys,math,datetime,os
BASE="https://retailiq-commerce-api.onrender.com"
if os.getenv("RUN_RETAILIQ_PROD_BENCHMARK")!="yes":raise SystemExit("Explicit production opt-in required")
phase=sys.argv[1];out=sys.argv[2];raw={};fail=[];orders=[];stock={}
def ts():return datetime.datetime.now(datetime.timezone.utc).isoformat()
start=ts()
email="retailiq-final-"+secrets.token_hex(5)+"@example.test";password=secrets.token_urlsafe(24)
with httpx.Client(base_url=BASE,timeout=120,follow_redirects=True,trust_env=False,proxy=os.environ.get("HTTPS_PROXY"),verify=ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))) as c:
 def req(label,method,path,expected=200,**kwargs):
    t=time.perf_counter()
    try:
      r=c.request(method,path,**kwargs);elapsed=round((time.perf_counter()-t)*1000,1);raw.setdefault(label,[]).append({"ms":elapsed,"status":r.status_code,"server_timing":r.headers.get("server-timing")})
      if r.status_code!=expected:raise RuntimeError(f"{label}: expected {expected}, got {r.status_code}")
      return r.json()
    except Exception as e:fail.append(str(e));raise
 try:
  catalog=req("first_catalog","GET","/products")
  p=next(p for p in catalog["items"] if p["stock"]>=2);pid=p["id"];stock["before"]=p["stock"]
  for _ in range(7):req("catalog","GET","/products")
  for _ in range(7):req("search","GET","/products",params={"q":p["name"].split()[0]})
  d=req("register","POST","/auth/register",201,json={"email":email,"password":password,"name":"RetailIQ synthetic release QA"});h={"Authorization":"Bearer "+d["token"]};req("logout","POST","/auth/logout",headers=h)
  for _ in range(5):
   d=req("login","POST","/auth/login",json={"email":email,"password":password});h={"Authorization":"Bearer "+d["token"]};req("account","GET","/account",headers=h);req("logout","POST","/auth/logout",headers=h)
  d=req("setup_login","POST","/auth/login",json={"email":email,"password":password});h={"Authorization":"Bearer "+d["token"]}
  aid=req("setup_address","POST","/addresses",201,headers=h,json={"label":"Fictional QA","line":"Imaginary QA lane","city":"Demo city","postal":"00000"})["id"]
  for i in range(7):req("cart_update","PUT",f"/cart/{pid}",headers=h,json={"quantity":1+(i%2)})
  for i in range(3):
   req("setup_cart","PUT",f"/cart/{pid}",headers=h,json={"quantity":1});key=secrets.token_hex(20);hh={**h,"Idempotency-Key":key}
   # If a response is lost, retry the SAME idempotency key, never create a fresh order.
   oid=None
   try:
    try:d=req("checkout","POST","/checkout",201,headers=hh,json={"address_id":aid})
    except Exception:d=req("checkout_recovery","POST","/checkout",201,headers=hh,json={"address_id":aid})
    oid=d["id"];orders.append(oid)
   finally:
    if oid:req("cancel","POST",f"/orders/{oid}/cancel",headers=h)
  stock["after"]=req("stock_verify","GET",f"/products/{pid}")["stock"]
  req("logout","POST","/auth/logout",headers=h)
 except Exception as e:fail.append(f"run stopped: {e}")
def stat(values):
 a=[x["ms"] for x in values if x["status"]<300]
 return {"n":len(a),"median_ms":round(statistics.median(a),1),"p95_ms":sorted(a)[math.ceil(.95*len(a))-1]} if a else {"n":0}
report={"phase":phase,"started_at":start,"ended_at":ts(),"first_catalog_note":"First observed request; cold only if independently corroborated by host logs.","summary":{k:stat(v) for k,v in raw.items()},"samples":raw,"errors":fail,"cancelled_test_order_ids":orders,"stock":stock}
open(out,"w").write(json.dumps(report,indent=2));print(json.dumps({k:report[k] for k in ("phase","started_at","ended_at","summary","errors","stock")},indent=2))
