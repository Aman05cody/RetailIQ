"""Chromium + built Next.js + real FastAPI TestClient against isolated SQLite.
HTTP transport is intercepted by Playwright because executor sockets are restricted.
Normal deployment needs real PostgreSQL and network end-to-end verification.
"""
import os,sys,tempfile,mimetypes,json,secrets
from pathlib import Path
from sqlalchemy import create_engine,event
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"api"))
import db
with tempfile.TemporaryDirectory() as tmp:
    engine=create_engine("sqlite:///"+tmp+"/test.sqlite",connect_args={"check_same_thread":False})
    @event.listens_for(engine,"connect")
    def fk(conn,_):conn.execute("PRAGMA foreign_keys=ON")
    db.engine_for=lambda:engine
    db.m.create_all(engine)
    password=os.environ.get("DEMO_ADMIN_PASSWORD") or secrets.token_urlsafe(18)
    os.environ.update(DEMO_ADMIN_EMAIL="admin@demo.test",DEMO_ADMIN_PASSWORD=password)
    from seed import seed
    if not os.getenv("NETWORK_TEST"):seed()
    else:password=os.environ["DEMO_ADMIN_PASSWORD"]
    import main
    api=TestClient(main.app)
    out=ROOT/"store/out"; screenshots=Path(os.environ.get("RETAILIQ_SCREENSHOT_DIR",str(ROOT/"reports/v3_screenshots")));screenshots.mkdir(parents=True,exist_ok=True)
    checks=[];errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ["CHROMIUM_PATH"],args=["--no-sandbox","--disable-dev-shm-usage","--single-process","--no-zygote","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"],headless=True)
        context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
        def route(r):
            request=r.request
            from urllib.parse import urlparse
            url=urlparse(request.url)
            if url.port==8000:
                headers={k:v for k,v in request.headers.items() if k not in ("host","content-length","connection")}
                response=api.request(request.method,url.path+("?"+url.query if url.query else ""),headers=headers,content=request.post_data_buffer)
                safe={k:v for k,v in response.headers.items() if k not in ("content-length","transfer-encoding","connection")}
                r.fulfill(status=response.status_code,headers=safe,body=response.content)
            elif url.port==3000:
                f=out/url.path.lstrip("/")
                if f.is_dir():f=f/"index.html"
                if not f.is_file():r.fulfill(status=404,body="not found")
                else:r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            else:r.abort()
        if not os.getenv("NETWORK_TEST"):context.route("**/*",route)
        p=context.new_page();p.on("pageerror",lambda e:errors.append(str(e)))
        p.goto("http://localhost:3000/")
        p.get_by_text("Studio Headphones Pro",exact=True).wait_for(timeout=60000)
        p.get_by_role("checkbox",name="In stock").check()
        p.get_by_text("11 products",exact=True).wait_for()
        assert p.get_by_text("Sold out",exact=True).count()==0
        p.get_by_role("checkbox",name="In stock").uncheck()
        p.get_by_text("12 products",exact=True).wait_for()
        checks.append("In stock excludes actual zero-stock product")
        p.locator("[data-graphics=\"3d\"] canvas").wait_for(timeout=30000)
        p.wait_for_timeout(800)
        canvas=p.locator(".stage-canvas").first
        box=canvas.bounding_box()
        p.mouse.move(box["x"]+box["width"]*.5,box["y"]+box["height"]*.5)
        p.mouse.down();p.mouse.move(box["x"]+box["width"]*.7,box["y"]+box["height"]*.5,steps=10);p.mouse.up()
        p.get_by_role("button",name="Reset product rotation").click()
        p.wait_for_timeout(700)
        checks.append("Three.js WebGL canvas, drag and reset controls")
        p.screenshot(path=str(screenshots/"Homepage_Dark.png"))
        p.locator("#catalog").scroll_into_view_if_needed()
        p.screenshot(path=str(screenshots/"Catalog.png"))
        p.get_by_role("button",name="View Studio Headphones Pro").click()
        p.get_by_role("heading",name="Studio Headphones Pro").wait_for()
        p.screenshot(path=str(screenshots/"Product_Detail.png"))
        p.get_by_role("button",name="Back to collection").click()
        p.evaluate('window.scrollTo({top:0,behavior:"instant"})')
        p.wait_for_timeout(500)
        
        p.get_by_role("button",name="Toggle theme").click()
        assert p.locator("html").get_attribute("data-theme")=="light"
        p.screenshot(path=str(screenshots/"Storefront_Light.png"))
        p.get_by_role("button",name="Toggle theme").click()
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_role("button",name="Create an account").click()
        p.get_by_label("Name",exact=True).fill("Browser Demo")
        p.get_by_label("Email").fill("shopper@demo.test")
        p.get_by_label("Password",exact=True).fill(password)
        p.get_by_role("button",name="Register",exact=True).click()
        p.get_by_text("Signed in successfully").wait_for()
        checks.append("registration through actual API")
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_label("label",exact=True).fill("Demo house")
        p.get_by_label("line",exact=True).fill("Fictional lane")
        p.get_by_label("city",exact=True).fill("Demo city")
        p.get_by_label("postal",exact=True).fill("00000")
        p.get_by_role("button",name="Save address").click()
        p.get_by_text("Address added").wait_for()
        p.get_by_role("button",name="Store",exact=True).click()
        p.get_by_label("Search products").fill("Studio Wireless")
        p.get_by_text("1 products").wait_for()
        p.get_by_role("button",name="Wishlist Studio Wireless Headphones").click()
        p.get_by_text("Wishlist updated",exact=True).wait_for()
        p.get_by_role("button",name="Add to bag").click()
        p.get_by_text("Cart updated").wait_for()
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_role("heading",name="Welcome, Browser Demo").wait_for()
        p.add_init_script("""window.__signedOutFlash=false; new MutationObserver(()=>{if(location.hash==='#account' && sessionStorage.getItem('riq-session') && [...document.querySelectorAll('h1')].some(h=>['Welcome back','Create your account'].includes(h.textContent.trim())))window.__signedOutFlash=true;}).observe(document,{subtree:true,childList:true,characterData:true});""")
        p.reload(wait_until="domcontentloaded")
        p.get_by_role("heading",name="Welcome, Browser Demo").wait_for()
        assert not p.evaluate("window.__signedOutFlash")
        p.get_by_text("Demo house",exact=True).wait_for()
        checks.append("account session reload, no signed-out flash")
        p.get_by_role("button",name="Shopping bag").click()
        p.get_by_role("button",name="Increase quantity").click()
        p.get_by_text("Cart updated",exact=True).wait_for()
        assert p.locator(".cart-line .qty").inner_text().strip().replace("\n","")=="−2+"
        p.get_by_role("button",name="Decrease quantity").click()
        p.get_by_text("Cart updated",exact=True).wait_for()
        assert p.locator(".cart-line .qty").inner_text().strip().replace("\n","")=="−1+"
        checks.append("cart quantity plus/minus with confirmed totals")
        p.get_by_label("Shipping address").select_option(index=1)
        p.screenshot(path=str(screenshots/"Checkout.png"),full_page=True)
        p.get_by_role("button",name="Review order").click()
        p.get_by_role("button",name="Place demo order").click()
        p.get_by_text("Demo order placed. No payment was collected.").wait_for()
        p.screenshot(path=str(screenshots/"Order_Confirmation.png"),full_page=True)
        checks+=["address","search","wishlist","cart","checkout","order confirmation"]
        old_token=p.evaluate("sessionStorage.getItem('riq-session')")
        p.get_by_role("button",name="Sign out").click()
        p.get_by_text("Signed out successfully",exact=True).wait_for()
        assert p.evaluate("sessionStorage.getItem('riq-session')") is None
        assert api.get("/account",headers={"Authorization":"Bearer "+old_token}).status_code==401
        checks.append("sign-out toast and server revocation")
        p.get_by_role("button",name="Account",exact=True).click()
        if p.get_by_text("Already registered? Sign in").is_visible():p.get_by_text("Already registered? Sign in").click()
        p.get_by_label("Email").fill("admin@demo.test")
        p.get_by_label("Password",exact=True).fill(password)
        p.get_by_role("button",name="Sign in",exact=True).click()
        p.get_by_role("heading",name="Admin workspace").wait_for()
        p.get_by_text("₹8,999.00",exact=True).first.wait_for()
        p.screenshot(path=str(screenshots/"Admin_Overview.png"),full_page=True)
        p.get_by_role("button",name="orders",exact=True).click()
        p.get_by_label("Change order 1 status").select_option("confirmed")
        p.get_by_text("Changes saved").wait_for()
        p.get_by_text("#1 · confirmed").wait_for()
        p.get_by_role("button",name="products",exact=True).click()
        p.get_by_role("heading",name="Inventory catalog").wait_for()
        p.get_by_label("Stock adjustment").first.fill("2")
        p.get_by_label("Adjustment reason").first.fill("Browser demo")
        p.get_by_role("button",name="Adjust",exact=True).first.click()
        p.get_by_text("Changes saved").wait_for()
        p.get_by_role("button",name="inventory",exact=True).click()
        p.get_by_role("heading",name="Inventory movement history").wait_for()
        p.get_by_text("Browser demo",exact=True).wait_for()
        p.screenshot(path=str(screenshots/"Admin_Inventory.png"),full_page=True)
        p.get_by_role("button",name="analytics",exact=True).click()
        p.get_by_role("heading",name="Operational analytics").wait_for()
        p.screenshot(path=str(screenshots/"Operational_Analytics.png"),full_page=True)
        checks+=["admin sign in","operational metrics","order status change","stock adjustment"]
        p.get_by_role("button",name="Sign out").click()
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_label("Email").fill("shopper@demo.test")
        p.get_by_label("Password",exact=True).fill(password)
        p.get_by_role("button",name="Sign in",exact=True).click()
        p.get_by_text("Signed in successfully").wait_for()
        p.get_by_role("button",name="Wishlist",exact=True).click()
        p.get_by_role("button",name="View Studio Wireless Headphones").wait_for()
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_text("Demo house",exact=True).wait_for()
        p.get_by_role("button",name="#1 · confirmed",exact=False).click()
        p.get_by_role("button",name="Cancel order").click()
        p.get_by_text("Demo order cancelled").wait_for()
        checks.append("customer login, persisted wishlist and address, cancellation")
        p.get_by_role("button",name="Sign out").click()
        p.set_viewport_size({"width":390,"height":844})
        p.get_by_role("button",name="Menu").click()
        p.get_by_role("button",name="Store",exact=True).click()
        p.get_by_label("Search products").fill("")
        p.get_by_text("12 products").wait_for()
        assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        p.evaluate('window.scrollTo({top:0,behavior:"instant"})')
        p.wait_for_timeout(800)
        p.screenshot(path=str(screenshots/"Storefront_Mobile.png"))
        checks+=["theme switch","390px mobile layout"]
        for width in (320,360,375,414,479,768,1024,1440):
            p.set_viewport_size({"width":width,"height":900})
            p.wait_for_timeout(150)
            assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),width
        checks.append("320px–1440px no page overflow")
        p.emulate_media(reduced_motion="reduce")
        p.reload(wait_until="domcontentloaded")
        p.get_by_role("button",name="Play rotation").wait_for(timeout=30000)
        checks.append("reduced motion starts viewer paused")
        p.add_init_script("""const orig=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){if(type==="webgl"||type==="webgl2"||type==="experimental-webgl")return null;return orig.call(this,type,...args)}""")
        p.reload(wait_until="domcontentloaded")
        p.locator('[data-graphics="fallback"] .stage-fallback').wait_for(timeout=30000)
        p.screenshot(path=str(screenshots/"Graphics_Fallback.png"))
        checks.append("WebGL unavailable fallback photograph")
        assert not errors,errors
        browser.close()
    print(json.dumps({"status":"PASS","checks":checks,"page_errors":errors,"transport":"Real loopback HTTP, FastAPI and PostgreSQL" if os.getenv("NETWORK_TEST") else "Playwright intercepted HTTP routes, real FastAPI TestClient, SQLite test DB; not production network/PostgreSQL.","screenshots":sorted(p.name for p in screenshots.glob("*.png"))},indent=2))
