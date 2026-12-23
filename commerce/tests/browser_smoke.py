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
    out=ROOT/"store/out"; screenshots=ROOT/"reports/screenshots";screenshots.mkdir(exist_ok=True)
    checks=[];errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ["CHROMIUM_PATH"],args=["--no-sandbox","--disable-dev-shm-usage","--single-process","--disable-gpu","--no-zygote"],headless=True)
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
        p.get_by_text("Studio Headphones Pro",exact=True).wait_for()
        p.screenshot(path=str(screenshots/"Storefront_Dark.png"),full_page=True)
        p.get_by_role("button",name="Toggle theme").click()
        assert p.locator("html").get_attribute("data-theme")=="light"
        p.screenshot(path=str(screenshots/"Storefront_Light.png"),full_page=True)
        p.get_by_role("button",name="Toggle theme").click()
        p.get_by_role("button",name="Account",exact=True).click()
        p.get_by_role("button",name="Create an account").click()
        p.get_by_label("Name",exact=True).fill("Browser Demo")
        p.get_by_label("Email").fill("shopper@demo.test")
        p.get_by_label("Password").fill(password)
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
        p.get_by_role("button",name="Add to bag").click()
        p.get_by_text("Cart updated").wait_for()
        p.get_by_role("button",name="Shopping bag").click()
        p.get_by_label("Shipping address").select_option(index=1)
        p.screenshot(path=str(screenshots/"Checkout.png"),full_page=True)
        p.get_by_role("button",name="Place demo order").click()
        p.get_by_text("Demo order placed. No payment was collected.").wait_for()
        p.screenshot(path=str(screenshots/"Order_Confirmation.png"),full_page=True)
        checks+=["address","search","wishlist","cart","checkout","order confirmation"]
        p.get_by_role("button",name="Sign out").click()
        p.get_by_role("button",name="Account",exact=True).click()
        if p.get_by_text("Already registered? Sign in").is_visible():p.get_by_text("Already registered? Sign in").click()
        p.get_by_label("Email").fill("admin@demo.test")
        p.get_by_label("Password").fill(password)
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
        p.screenshot(path=str(screenshots/"Admin_Inventory.png"),full_page=True)
        checks+=["admin sign in","operational metrics","order status change","stock adjustment"]
        p.get_by_role("button",name="Sign out").click()
        p.set_viewport_size({"width":390,"height":844})
        p.get_by_role("button",name="Menu").click()
        p.get_by_role("button",name="Store",exact=True).click()
        p.get_by_label("Search products").fill("")
        p.get_by_text("12 products").wait_for()
        assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        p.screenshot(path=str(screenshots/"Storefront_Mobile.png"),full_page=True)
        checks+=["theme switch","390px mobile layout"]
        assert not errors,errors
        browser.close()
    print(json.dumps({"status":"PASS","checks":checks,"page_errors":errors,"transport":"Real loopback HTTP, FastAPI and PostgreSQL" if os.getenv("NETWORK_TEST") else "Playwright intercepted HTTP routes, real FastAPI TestClient, SQLite test DB; not production network/PostgreSQL.","screenshots":sorted(p.name for p in screenshots.glob("*.png"))},indent=2))
