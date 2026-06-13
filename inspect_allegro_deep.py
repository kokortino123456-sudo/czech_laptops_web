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
        
        body_len = await page.evaluate("document.body?.innerHTML?.length || 0")
        print(f"Page title: {await page.title()}")
        print(f"Body HTML length: {body_len}")
        
        # Check what's in body
        body_text = await page.evaluate("document.body?.innerText?.substring(0, 1000) || 'empty'")
        print(f"\nBody text:\n{body_text}")
        
        # Count total elements
        total = await page.evaluate("document.querySelectorAll('*').length")
        print(f"\nTotal DOM elements: {total}")
        
        # Check for specific allegro classes
        for sel in [
            "[class*=mp7g]", "[class*=m7er]", "[class*=mgn2]", "[class*=mp0t]",
            "[class*=l1qs9]", "[class*=l1jot]", "[class*=mg9e]",
            "img", "a[href]", "button", "script"
        ]:
            count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
            if count > 0:
                print(f"  '{sel}': {count}")
        
        # Check URLs
        urls = await page.evaluate("Array.from(document.querySelectorAll('a[href]')).slice(0,10).map(a => a.href.substring(0,100))")
        print(f"\nFirst 10 links:")
        for u in urls:
            print(f"  {u}")
        
        await browser.close()

asyncio.run(main())
