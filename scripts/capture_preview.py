"""Render the offline HTML preview and verify click-through navigation.
Requires Playwright and a Chromium installation; not required to use the HTML.
"""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/"preview/screenshots";out.mkdir(parents=True,exist_ok=True)
pages=["Executive","Sales","Customers","Cohorts","Products","Logistics"]
with sync_playwright() as p:
    exe=os.environ.get("CHROMIUM_PATH")
    browser=p.chromium.launch(executable_path=exe if exe and Path(exe).exists() else None,headless=True,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
    errors=[];page.on("pageerror",lambda err:errors.append(str(err)))
    page.goto((ROOT/"preview/RetailIQ_Preview.html").as_uri(),wait_until="load")
    results=[]
    for index,name in enumerate(pages):
        page.locator("nav").get_by_role("button",name=name,exact=True).click()
        page.wait_for_function(f"document.querySelectorAll('nav button')[{index}].classList.contains('active')")
        page.screenshot(path=str(out/(name+".png")),full_page=True)
        title=page.locator("h1").inner_text()
        assert title and page.locator(".kpi").count()==4
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"Horizontal overflow {name}"
        results.append({"page":name,"heading":title,"screenshot":name+".png","navigation":"PASS"})
    page.locator("nav").get_by_role("button",name="Cohorts",exact=True).click()
    page.select_option("#off","6")
    assert "Month 6" in page.locator(".kpi-value").first.inner_text()
    page.locator("nav").get_by_role("button",name="Executive",exact=True).click()
    page.locator('[data-metric="orders"]').click()
    assert "Delivered orders" in page.locator(".chart-topmetric").inner_text()
    page.locator('[data-period="all"]').click()
    assert "96,478" in page.locator(".chart-topmetric").inner_text()
    page.locator('[data-metric="sales"]').click()
    assert "R$13.22M" in page.locator(".chart-topmetric").inner_text()
    page.locator('[data-period="complete"]').click()
    page.locator(".point").first.hover()
    assert page.locator(".tooltip.show").count()==1
    page.mouse.move(1170,30)
    page.locator("#mode").click()
    assert page.locator("body.dark").count()==1
    page.mouse.move(1170,30)
    page.screenshot(path=str(out/"Executive_Dark.png"),full_page=True)
    for name in pages[1:]:
        page.locator("nav").get_by_role("button",name=name,exact=True).click()
        assert page.locator("body.dark").count()==1
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.locator("nav").get_by_role("button",name="Executive",exact=True).click()
    page.locator("#mode").click()
    assert page.locator("body.dark").count()==0
    page.set_viewport_size({"width":390,"height":844})
    page.locator("nav").get_by_role("button",name="Executive",exact=True).click()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),"Mobile overflow"
    for name in pages:
        page.locator("nav").get_by_role("button",name=name,exact=True).click()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"),f"Mobile overflow {name}"
    page.locator("nav").get_by_role("button",name="Executive",exact=True).click()
    page.screenshot(path=str(out/"Executive_Mobile.png"),full_page=True)
    assert not errors,errors
    browser.close()
report={"status":"PASS","browser":"Chromium via Playwright","pages":results,"cohort_offset_control":"PASS","mobile_all_pages_no_horizontal_overflow":"PASS","executive_metric_switch":"PASS","executive_period_switch":"PASS","theme_toggle":"PASS","dark_navigation_all_pages":"PASS","chart_tooltip":"PASS","javascript_errors":errors,
        "note":"Screenshots of standalone browser design preview using aggregate data, not actual Power BI Desktop."}
(ROOT/"reports/generated/powerbi/browser_preview_validation.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
