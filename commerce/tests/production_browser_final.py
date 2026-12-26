"""Opt-in real production browser smoke. Creates fictional QA account and a cancellable demo order.
Use only against RetailIQ with explicit owner authorization. Requires playwright Chromium.
Set RUN_RETAILIQ_PROD_BROWSER=yes and CHROMIUM_PATH; optional HTTPS_PROXY for restricted environments.
The original recorded test used Chromium SwiftShader and a restricted execution proxy.
No test credentials are printed or stored.
"""
import os,secrets,json
from pathlib import Path
from playwright.sync_api import sync_playwright
if os.getenv("RUN_RETAILIQ_PROD_BROWSER")!="yes":raise SystemExit("Explicit opt-in required: RUN_RETAILIQ_PROD_BROWSER=yes")
out=Path(os.getenv("RETAILIQ_SCREENSHOT_DIR","reports/v3_production_screenshots"));out.mkdir(parents=True,exist_ok=True)
email="retailiq-final-browser-"+secrets.token_hex(5)+"@example.test";pw=secrets.token_urlsafe(24)
checks=[];errors=[];console=[];order_placed=False
with sync_playwright() as pl:
 b=pl.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),proxy={"server":os.environ["HTTPS_PROXY"]} if os.getenv("HTTPS_PROXY") else None,args=["--no-sandbox","--disable-dev-shm-usage","--single-process","--no-zygote","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
 p=b.new_page(ignore_https_errors=os.getenv("ALLOW_TEST_PROXY_CERT")=="yes",viewport={"width":1440,"height":1000},device_scale_factor=1)
 p.set_default_timeout(60000)
 p.on("pageerror",lambda e:errors.append(str(e)))
 p.on("console",lambda m:console.append(m.text) if m.type=="error" else None)
 try:
  r=p.goto("https://retail-iq-smoky.vercel.app/",wait_until="domcontentloaded",timeout=70000)
  assert r.status==200
  p.get_by_role("heading",name="Find your own frequency.").wait_for()
  p.get_by_text("12 products",exact=True).wait_for()
  checks.append("new public homepage and actual API catalog")
  p.locator('[data-graphics="3d"] canvas').wait_for(timeout=40000)
  p.get_by_role("button",name="Reset product rotation").click()
  p.wait_for_timeout(700)
  p.screenshot(path=str(out/"Production_Homepage.png"))
  canvas=p.locator(".stage-canvas").first;box=canvas.bounding_box()
  p.mouse.move(box["x"]+box["width"]*.5,box["y"]+box["height"]*.5)
  p.mouse.down();p.mouse.move(box["x"]+box["width"]*.7,box["y"]+box["height"]*.5,steps=8);p.mouse.up()
  checks.append("real WebGL scene and drag")
  p.get_by_role("button",name="Toggle theme").click()
  assert p.locator("html").get_attribute("data-theme")=="light"
  p.screenshot(path=str(out/"Production_Light.png"))
  p.get_by_role("button",name="Toggle theme").click();checks.append("both themes")
  p.get_by_role("button",name="Shop the collection").click()
  catalog=p.request.get("https://retailiq-commerce-api.onrender.com/products?limit=48").json()
  stocked=sum(row["stock"]>0 for row in catalog["items"])
  assert catalog["total"]<=48
  p.get_by_role("checkbox",name="In stock").check()
  p.get_by_text(f"{stocked} products",exact=True).wait_for()
  assert p.get_by_text("Sold out",exact=True).count()==0
  if stocked<catalog["total"]:checks.append("In stock excludes zero-stock products")
  p.get_by_role("checkbox",name="In stock").uncheck()
  p.get_by_text(f"{catalog['total']} products",exact=True).wait_for()
  p.get_by_label("Search products").fill("Tide")
  p.get_by_text("3 products",exact=True).wait_for()
  p.get_by_label("Sort products").select_option("price_asc")
  p.get_by_label("Maximum price").fill("1500")
  p.get_by_text("2 products",exact=True).wait_for()
  p.evaluate('document.getElementById("catalog").scrollIntoView({behavior:"instant"})');p.wait_for_timeout(400)
  p.screenshot(path=str(out/"Production_Catalog.png"))
  p.get_by_role("button",name="View Tide Insulated Tumbler").click()
  p.get_by_role("heading",name="Tide Insulated Tumbler").wait_for()
  p.screenshot(path=str(out/"Production_Detail.png"));checks.append("search, sort, price filter and real product detail")
  p.get_by_role("button",name="Account",exact=True).click()
  p.get_by_role("button",name="Create an account").click()
  p.get_by_label("Name",exact=True).fill("RetailIQ Final Synthetic QA")
  p.get_by_label("Email",exact=True).fill(email)
  p.get_by_label("Password",exact=True).fill(pw)
  p.get_by_role("button",name="Register",exact=True).click()
  p.get_by_text("Signed in successfully",exact=True).wait_for()
  checks.append("production customer signup")
  p.get_by_role("button",name="Account",exact=True).click()
  for label,value in [("label","Synthetic QA"),("line","Fictional Demo Lane"),("city","Demo City"),("postal","00000")]:p.get_by_label(label,exact=True).fill(value)
  p.get_by_role("button",name="Save address").click()
  p.get_by_text("Address added",exact=True).wait_for()
  p.get_by_role("button",name="Store",exact=True).click()
  p.get_by_label("Search products").fill("Tide Insulated Tumbler")
  p.get_by_text("1 products",exact=True).wait_for()
  p.get_by_role("button",name="Wishlist Tide Insulated Tumbler").click()
  p.get_by_text("Wishlist updated",exact=True).wait_for()
  p.get_by_role("button",name="Add to bag",exact=True).click()
  p.get_by_text("Cart updated",exact=True).wait_for()
  p.get_by_role("button",name="Account",exact=True).click()
  p.get_by_role("heading",name="Welcome, RetailIQ Final Synthetic QA").wait_for()
  p.add_init_script("""window.__signedOutFlash=false; new MutationObserver(()=>{if(location.hash==='#account' && sessionStorage.getItem('riq-session') && [...document.querySelectorAll('h1')].some(h=>['Welcome back','Create your account'].includes(h.textContent.trim())))window.__signedOutFlash=true;}).observe(document,{subtree:true,childList:true,characterData:true});""")
  p.reload(wait_until="domcontentloaded")
  p.get_by_role("heading",name="Welcome, RetailIQ Final Synthetic QA").wait_for()
  assert not p.evaluate("window.__signedOutFlash"), "signed-out UI flashed while restoring session"
  p.get_by_text("Synthetic QA",exact=True).wait_for()
  p.screenshot(path=str(out/"Production_Session_Reload.png"))
  p.get_by_role("button",name="Wishlist",exact=True).click();p.get_by_role("button",name="View Tide Insulated Tumbler").wait_for()
  p.get_by_role("button",name="Shopping bag",exact=True).click();p.get_by_text("Tide Insulated Tumbler",exact=True).wait_for()
  p.get_by_role("button",name="Increase quantity").click()
  p.get_by_text("Cart updated",exact=True).wait_for()
  assert p.locator(".cart-line .qty").inner_text().strip().replace("\n","")=="−2+"
  p.get_by_role("button",name="Decrease quantity").click()
  p.get_by_text("Cart updated",exact=True).wait_for()
  assert p.locator(".cart-line .qty").inner_text().strip().replace("\n","")=="−1+"
  checks.append("cart plus and minus confirmed")
  checks.append("reload restores account before signed-out UI; persisted address, cart and wishlist")
  p.get_by_role("button",name="Account",exact=True).click()
  old_token=p.evaluate("sessionStorage.getItem('riq-session')")
  p.get_by_role("button",name="Sign out",exact=True).click()
  p.get_by_text("Signed out successfully",exact=True).wait_for()
  p.get_by_role("heading",name="Find your own frequency.").wait_for()
  assert p.evaluate("sessionStorage.getItem('riq-session')") is None
  response=p.request.get("https://retailiq-commerce-api.onrender.com/account",headers={"Authorization":"Bearer "+old_token})
  assert response.status==401
  checks.append("logout revokes old server token")
  p.get_by_role("button",name="Account",exact=True).click()
  p.get_by_role("heading",name="Welcome back").wait_for()
  p.get_by_label("Email",exact=True).fill(email);p.get_by_label("Password",exact=True).fill(pw)
  p.get_by_role("button",name="Sign in",exact=True).click()
  p.get_by_text("Signed in successfully",exact=True).wait_for()
  p.get_by_role("button",name="Wishlist",exact=True).click();p.get_by_role("button",name="View Tide Insulated Tumbler").wait_for()
  p.get_by_role("button",name="Shopping bag",exact=True).click()
  p.get_by_text("Tide Insulated Tumbler",exact=True).wait_for()
  p.get_by_label("Shipping address").select_option(index=1)
  p.get_by_role("button",name="Review order").click()
  p.screenshot(path=str(out/"Production_Checkout.png"))
  checks.append("address, wishlist, bag and login/logout persistence")
  current_token=p.evaluate("sessionStorage.getItem('riq-session')")
  assert p.request.get("https://retailiq-commerce-api.onrender.com/admin/metrics",headers={"Authorization":"Bearer "+current_token}).status==403
  checks.append("customer forbidden from operational admin data")
  order_placed=True
  p.get_by_role("button",name="Place demo order").click()
  p.get_by_text("Demo order placed. No payment was collected.",exact=True).wait_for()
  order_placed=True
  p.screenshot(path=str(out/"Production_Order.png"))
  p.get_by_role("button",name="Cancel order").click()
  p.get_by_text("Demo order cancelled",exact=True).wait_for()
  order_placed=False
  checks.append("simulated checkout, order detail and cancellation")
  p.get_by_role("button",name="Sign out",exact=True).click()
  p.get_by_role("heading",name="Find your own frequency.").wait_for()
  p.goto("https://retail-iq-smoky.vercel.app/#admin",wait_until="domcontentloaded");p.get_by_role("heading",name="Protected admin operations").wait_for()
  checks.append("anonymous admin route protected")
  p.goto("https://retail-iq-smoky.vercel.app/#shop",wait_until="domcontentloaded")
  p.set_viewport_size({"width":390,"height":844});p.emulate_media(reduced_motion="reduce");p.reload(wait_until="domcontentloaded")
  p.get_by_role("heading",name="Find your own frequency.").wait_for()
  p.locator('[data-graphics="3d"] canvas').wait_for()
  p.get_by_role("button",name="Play rotation").wait_for()
  p.evaluate('window.scrollTo({top:0,behavior:"instant"})');p.wait_for_timeout(700)
  assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
  p.screenshot(path=str(out/"Production_Mobile.png"));checks.append("mobile and reduced motion")
  p.get_by_role("button",name="Menu",exact=True).click();p.get_by_role("button",name="Intelligence",exact=True).click()
  p.get_by_role("link",name="Launch historical dashboard").wait_for()
  assert p.get_by_role("link",name="Launch historical dashboard").get_attribute("href")=="https://retailiq-web-five.vercel.app"
  checks.append("historical BI link")
  assert not errors,errors
  print(json.dumps({"status":"PASS","checks":checks,"page_errors":errors,"console_errors":console,"scope":"actual production customer browser; new fictional QA customer and cancelled demo order retained."},indent=2))
 except Exception as e:
  # Do not log test account credentials. If UI cancellation didn't finish, clean up only orders belonging to this QA session via API.
  if order_placed:
   try:
    import httpx,ssl
    with httpx.Client(base_url="https://retailiq-commerce-api.onrender.com",proxy=os.getenv("HTTPS_PROXY"),trust_env=False,verify=ssl.create_default_context(),timeout=60) as c:
     rr=c.post("/auth/login",json={"email":email,"password":pw});rr.raise_for_status();h={"Authorization":"Bearer "+rr.json()["token"]}
     for o in c.get("/orders",headers=h).json():
      if o["status"] in ("placed","confirmed"): c.post("/orders/"+str(o["id"])+"/cancel",headers=h).raise_for_status()
     c.post("/auth/logout",headers=h)
   except Exception: print("Fallback cancellation could not be confirmed for QA customer.")
  print(json.dumps({"status":"FAILED","completed":checks,"error":str(e),"page_errors":errors,"console_errors":console,"possible_qa_order":order_placed},indent=2));raise SystemExit(1)
 finally:b.close()
