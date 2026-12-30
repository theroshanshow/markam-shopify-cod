"""Offline browser checks with synthetic orders. Run python test.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as engine:
    browser = engine.chromium.launch()
    page = browser.new_page(viewport={"width": 360, "height": 780})
    errors, requests = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: requests.append(req.url) if req.url.startswith("http") else None)
    page.goto(Path("index.html").resolve().as_uri())
    page.set_default_timeout(3000)
    page.click("#demo")
    assert page.locator("article").count() == 3
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.select_option("#language", "Hinglish")
    page.locator("article button").first.click()
    assert "Namaste" in page.input_value("#message") and page.is_disabled("#send")
    page.click("#close")
    page.on("dialog", lambda dialog: dialog.accept())

    def upload(data):
        page.set_input_files("#file", {"name": "orders.csv", "mimeType": "text/csv", "buffer": data})

    header = page.evaluate("example.split('\\n')[0]")
    row = '#44,"Test, Customer",+91 90000 00000,COD,1200,INR,pending,unfulfilled,'
    invalid = ["paid", "cancelled", "fulfilled", "card", "usd"]
    variants = [row.replace("pending", "paid"), row+"2026-01-01",
                row.replace("unfulfilled", "fulfilled"), row.replace("COD", "Card"),
                row.replace("INR", "USD")]
    rows = [header, row, row] + [r.replace("#44", key) for key, r in zip(invalid, variants)]
    upload("\r\n".join(rows).encode())
    page.get_by_text("Test, Customer", exact=False).wait_for()
    assert page.locator("article").count() == 1
    summary = page.inner_text("#notice")
    assert "6 rows skipped" in summary and "Duplicate 1" in summary
    assert all(private not in summary for private in ["Customer", "#44", "90000", "1200"])
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.evaluate("window.open = url => {window.draftURL = url}")
    page.click("article button")
    page.click("#send")
    assert page.evaluate("window.draftURL.startsWith('https://wa.me/919000000000?text=')")
    page.select_option("article select", "Confirmed")
    with page.expect_download() as download:
        page.click("#save")
    saved = download.value.path().read_bytes()
    page.reload()
    upload(saved)
    page.locator("article").wait_for()
    assert page.input_value("article select") == "Confirmed"
    page.select_option("#filter", "Pending")
    assert page.locator("article").count() == 0
    page.fill("#query", "Customer")
    upload((header + "\n" + variants[3]).encode())
    page.get_by_text("1 row skipped", exact=False).wait_for()
    assert "Non-COD 1" in page.inner_text("#notice")
    assert page.input_value("#query") == "Customer" and page.input_value("#filter") == "Pending"
    assert page.evaluate("orders.length === 1 && orders[0].status === 'Confirmed'")
    upload(b"bad data")
    page.get_by_text("Missing column:", exact=False).wait_for()
    assert page.input_value("#query") == "Customer" and page.input_value("#filter") == "Pending"
    assert page.evaluate("orders.length === 1 && orders[0].status === 'Confirmed'")
    upload(saved)
    page.get_by_text("CSV imported", exact=False).wait_for()
    assert "skipped" not in page.inner_text("#notice")
    assert page.input_value("#query") == "Customer" and page.input_value("#filter") == "Pending"
    assert page.locator("article").count() == 0
    assert page.evaluate("""progress([{...orders[0],name:'=1+1'}]).includes("'=1+1")""")
    assert not errors and not requests, (errors, requests)
    browser.close()
    print("COD browser checks passed")
