import asyncio, json
from playwright.async_api import async_playwright

URLS = [
    ("https://www.alza.cz/notebooky/18855843.htm", "Alza"),
    ("https://allegro.cz/kategorie/notebooky-320002", "Allegro"),
    ("https://www.planeo.cz/notebooky", "Planeo"),
]

async def check(url, name):
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_timeout(5000)
        print(f"\n=== {name} ===")
        print(f"Title: {await page.title()}")
        
        selectors = [
            ("data-role=offer-tile", "div[data-role='offer-tile']"),
            ("a.l1qs9.l1jot", "a.l1qs9.l1jot"),
            ("[data-testid=product-card]", "[data-testid='product-card']"),
            ("[data-testid*=product]", "[data-testid*=product]"),
            ("[data-testid*=card]", "[data-testid*=card]"),
            ("[class*=product]", "[class*=product]"),
            ("[class*=card]", "[class*=card]"),
            ("[class*=price]", "[class*=price]"),
            ("article", "article"),
            ("a[href*='notebook']", "a[href*='notebook']"),
            ("a[href*='.htm']", "a[href*='.htm']"),
        ]
        
        for label, sel in selectors:
            count = await page.evaluate(f'document.querySelectorAll("{sel}").length')
            if count > 0:
                print(f"  {label}: {count}")
        
        await browser.close()

async def main():
    for url, name in URLS:
        try:
            await check(url, name)
        except Exception as e:
            print(f"\n=== {name} FAILED: {e} ===")

asyncio.run(main())
