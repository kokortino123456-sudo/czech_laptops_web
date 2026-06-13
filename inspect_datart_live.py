import asyncio, json
from playwright.async_api import async_playwright

async def inspect(url, name):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)
        
        # Get all product-like elements
        for sel in [
            "div.carousel-item[data-gtm-data-product]",
            "[data-qa='product-card']",
            "[data-qa='actual-price']",
            "a.link-header.link-detail",
            "h3.c-title",
            "[class*=product]",
            "[class*=card]",
            "[data-gtm-data-product]"
        ]:
            count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
            if count > 0:
                print(f"{name}: '{sel}' -> {count}")
        
        # Get the actual HTML of first few product cards
        cards = await page.query_selector_all("a.link-header.link-detail")
        print(f"\n{name}: First 3 card HTML snippets:")
        for i, c in enumerate(cards[:3]):
            html = await c.inner_html()
            text = await c.inner_text()
            href = await c.get_attribute("href")
            print(f"\n--- Card {i+1} ---")
            print(f"  href: {href}")
            print(f"  text: {text[:200]}")
            print(f"  innerHTML[:300]: {html[:300]}")
            break  # Just one for now
        
        # Check price elements
        prices = await page.query_selector_all("[data-qa='actual-price']")
        if prices:
            for i, p in enumerate(prices[:3]):
                text = await p.inner_text()
                print(f"\nPrice {i+1}: {text[:100]}")
        
        # Check data-gtm-data-product
        gtm_items = await page.query_selector_all("[data-gtm-data-product]")
        print(f"\nGTM items: {len(gtm_items)}")
        if gtm_items:
            gtm = await gtm_items[0].get_attribute("data-gtm-data-product")
            print(f"First GTM: {gtm[:300]}")
        
        await browser.close()

asyncio.run(inspect("https://www.datart.cz/pc-notebooky.html", "Datart"))
