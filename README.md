
# Czech Laptop Price Tracker

Monitors notebook prices across Czech retailers with filtering and sorting.

**Supported stores:** Alza, Smarty, Datart, Planeo

## Features

- Live price scraping from 4 Czech e-shops (7,200+ laptops)
- Filters: store, CPU, GPU model/VRAM, RAM, category, panel type, brand, price range, sale
- Spec-based auto-categorization (gaming/MacBook/basic)
- Dark mode, responsive design
- Refresh data on demand (per-store or all)

## Tech

- **Backend:** FastAPI, SQLAlchemy, SQLite, Playwright, httpx, BeautifulSoup
- **Frontend:** Vanilla JS, CSS custom properties
- **Scraping:** Real Chrome for Alza/Smarty (Cloudflare bypass), async httpx for Datart/Planeo

## Run

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
