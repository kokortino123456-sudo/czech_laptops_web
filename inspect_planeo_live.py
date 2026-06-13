import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.planeo.cz/notebooky", wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)
        
        print(f"Title: {await page.title()}")
        
        # Get data-testid values
        testids = await page.evaluate("() => { const r = new Set(); document.querySelectorAll('[data-testid]').forEach(el => r.add(el.getAttribute('data-testid'))); return Array.from(r); }")
        print(f"data-testid values:")
        for t in testids:
            count = await page.evaluate(f'document.querySelectorAll("[data-testid=\'{t}\']").length')
            print(f"  {t}: {count}")
        
        # Common selectors
        for sel in [
            "[class*=product]", "[class*=card]", "[class*=tile]", "[class*=item]",
            "[class*=listing]", "[class*=grid]", "[class*=catalog]", "[class*=category]",
            "[data-product-id]", "[data-id]", "[data-role]",
            "article", "li.product", ".product", ".card", ".item", ".tile",
            "a[href*='/p/']", "a[href*='/notebooky/']",
            "[data-gtm]", "[data-ga]", "[data-events]",
            "[class*=price]", "[class*=cena]", "[class*=title]",
            "h2", "h3"
        ]:
            count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
            if count > 0:
                print(f"  '{sel}': {count}")
        
        # First product-like element
        for sel in ["[data-testid*=product]", "[class*=product]"]:
            els = await page.query_selector_all(sel)
            if els:
                html = await els[0].inner_html()
                text = await els[0].inner_text()
                print(f"\nFirst '{sel}':")
                print(f"  text: {text[:300]}")
                print(f"  html: {html[:500]}")
                break
        
        # Check price elements
        prices = await page.query_selector_all("[class*=price]")
        if prices:
            for i, p in enumerate(prices[:3]):
                text = await p.inner_text()
                parent_tag = await p.evaluate("el => el.tagName + '.' + (el.className || '')")
                print(f"\nPrice {i+1} ({parent_tag}): {text[:100]}")
        
        await browser.close()

asyncio.run(main())
