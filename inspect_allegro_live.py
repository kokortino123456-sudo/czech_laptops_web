import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        await page.goto("https://allegro.cz/kategorie/notebooky-320002", wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)
        print(f"Title: {await page.title()}")
        
        # Get all data-role attributes
        roles = await page.evaluate("() => { const r = new Set(); document.querySelectorAll('[data-role]').forEach(el => r.add(el.getAttribute('data-role'))); return Array.from(r); }")
        print(f"data-roles: {roles}")
        
        # Get common allegro selectors
        for sel in [
            "[data-role='offer-tile']", "[data-role='opbox-offers-list']",
            "[data-role='navigation-next-button']", "[data-role='navigation']",
            "[data-analytics-view-custom-item-id]",
            "[data-item]", "[class*=offer]", "[class*=tile]",
            "[class*=listing]", "[class*=grid]", "[class*=product]",
            "[data-role='search']", "[data-role='search-results']",
            "[data-box-name]", ".mp7g_oh", ".m7er_k4"
        ]:
            count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
            if count > 0:
                print(f"  {sel}: {count}")
        
        # Get first product-like element
        html_sample = await page.evaluate("() => { const first = document.querySelector('[data-role]'); return first ? first.outerHTML.substring(0, 500) : 'none'; }")
        print(f"\nFirst data-role element:\n{html_sample}")
        
        await browser.close()

asyncio.run(main())
