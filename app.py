import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
import logging
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, func
from sqlalchemy.orm import Session

from models import Laptop, StoreStatus
from scraper_manager import ScraperManager

KNOWN_BRANDS = [
    "ASUS", "Lenovo", "Dell", "HP", "Apple", "Acer", "MSI", "GIGABYTE",
    "Huawei", "Samsung", "LG", "Microsoft", "Razer", "Xiaomi", "Fujitsu",
    "Toshiba", "Panasonic", "Vaio", "Honor", "Asus", "Alza",
]


def extract_brand(name: str) -> str | None:
    if not name:
        return None
    first_word = name.split()[0].rstrip(",").strip()
    for brand in KNOWN_BRANDS:
        if first_word.upper() == brand.upper():
            return brand
        if name.upper().startswith(brand.upper()):
            return brand
    return first_word


def extract_vram(gpu_model: str | None) -> int | None:
    if not gpu_model:
        return None
    m = re.search(r'(\d+)\s*GB', gpu_model)
    if m:
        v = int(m.group(1))
        if v in (2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 48):
            return v
    return None


def clean_gpu_model(gpu_model: str | None) -> str | None:
    if not gpu_model:
        return None
    cleaned = gpu_model
    # Remove wattage anywhere
    cleaned = re.sub(r'\s+\d+\s*W', '', cleaned)
    # Remove VRAM like "12GB", "8 GB" (with optional GDDR/DDR suffix)
    cleaned = re.sub(r'\s+\d+\s*GB(?:\s*(?:GDDR|DDR)\d*)?', '', cleaned)
    # Normalize Intel integrated
    if 'UHD Graphics' in cleaned or 'Iris Xe' in cleaned or cleaned == 'Intel Graphics' or 'Intel UHD' in cleaned:
        return 'Intel UHD'
    # Normalize AMD integrated (Radeon without dedicated GPU markers)
    if 'Radeon' in cleaned and 'RX' not in cleaned and 'GeForce' not in cleaned and 'RTX' not in cleaned:
        return 'AMD Radeon Integrated'
    cleaned = cleaned.strip()
    return cleaned


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = "laptops.db"
manager = ScraperManager(db_path=DB_PATH)
engine = create_engine(f"sqlite:///{DB_PATH}")
refresh_in_progress = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    yield
    logger.info("Shutting down...")


app = FastAPI(title="Laptop Price Tracker CZ", lifespan=lifespan)
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/api/laptops")
def get_laptops(
    store: list[str] = Query(default=[], alias="store"),
    cpu_manufacturer: list[str] = Query(default=[], alias="cpu"),
    gpu_manufacturer: list[str] = Query(default=[], alias="gpu"),
    gpu_model: list[str] = Query(default=[], alias="gpumodel"),
    category: list[str] = Query(default=[], alias="cat"),
    brand: list[str] = Query(default=[], alias="brand"),
    ram_min: int | None = Query(default=None),
    ram_max: int | None = Query(default=None),
    vram_min: int | None = Query(default=None),
    vram_max: int | None = Query(default=None),
    panel_type: list[str] = Query(default=[], alias="panel"),
    price_min: int | None = Query(default=None),
    price_max: int | None = Query(default=None),
    on_sale: bool | None = Query(default=None),
    sort_by: str = Query(default="price_czk"),
    order: str = Query(default="asc"),
    search: str | None = Query(default=None),
):
    with Session(engine) as session:
        q = session.query(Laptop)

        if store:
            q = q.filter(Laptop.store.in_(store))
        if category:
            q = q.filter(Laptop.category.in_(category))
        if cpu_manufacturer:
            q = q.filter(Laptop.cpu_manufacturer.in_(cpu_manufacturer))
        if gpu_manufacturer:
            q = q.filter(Laptop.gpu_manufacturer.in_(gpu_manufacturer))
        if ram_min is not None:
            q = q.filter(Laptop.ram_gb >= ram_min)
        if ram_max is not None:
            q = q.filter(Laptop.ram_gb <= ram_max)
        if panel_type:
            q = q.filter(Laptop.panel_type.in_(panel_type))
        if price_min is not None:
            q = q.filter(Laptop.price_czk >= price_min)
        if price_max is not None:
            q = q.filter(Laptop.price_czk <= price_max)
        if on_sale is True:
            q = q.filter(Laptop.price_original_czk.isnot(None))
        elif on_sale is False:
            q = q.filter(Laptop.price_original_czk.is_(None))
        if search:
            q = q.filter(Laptop.name.ilike(f"%{search}%"))

        laptops = q.all()

    # GPU model filter (on cleaned name) + VRAM filter
    if gpu_model or vram_min is not None or vram_max is not None:
        filtered = []
        for l in laptops:
            cleaned = clean_gpu_model(l.gpu_model)
            if gpu_model and cleaned not in gpu_model:
                continue
            vram = extract_vram(l.gpu_model)
            if vram_min is not None and (vram is None or vram < vram_min):
                continue
            if vram_max is not None and (vram is None or vram > vram_max):
                continue
            filtered.append(l)
        laptops = filtered

    sort_map = {
        "price_czk": lambda l: l.price_czk or 0,
        "name": lambda l: l.name or "",
        "ram_gb": lambda l: l.ram_gb or 0,
        "storage_gb": lambda l: l.storage_gb or 0,
    }
    sort_key = sort_map.get(sort_by, sort_map["price_czk"])
    laptops.sort(key=sort_key, reverse=(order == "desc"))

    return [
        {
            "id": l.id,
            "store": l.store,
            "url": l.url,
            "name": l.name,
            "category": l.category,
            "brand": extract_brand(l.name),
            "price_czk": l.price_czk,
            "price_original_czk": l.price_original_czk,
            "discount_percent": round(100 - (l.price_czk / l.price_original_czk * 100)) if l.price_original_czk and l.price_czk else None,
            "cpu_manufacturer": l.cpu_manufacturer,
            "cpu_model": l.cpu_model,
            "gpu_manufacturer": l.gpu_manufacturer,
            "gpu_model": clean_gpu_model(l.gpu_model),
            "vram_gb": extract_vram(l.gpu_model),
            "ram_gb": l.ram_gb,
            "panel_type": l.panel_type,
            "screen_size": l.screen_size,
            "storage_gb": l.storage_gb,
            "updated_at": l.updated_at.isoformat() if l.updated_at else None,
        }
        for l in laptops
    ]


@app.post("/api/refresh")
async def trigger_refresh():
    global refresh_in_progress
    if refresh_in_progress:
        return JSONResponse(
            {"message": "Refresh already in progress"}, status_code=409
        )
    refresh_in_progress = True
    asyncio.create_task(_do_refresh())
    return {"message": "Refresh started"}


@app.get("/api/stores")
def get_stores():
    with Session(engine) as session:
        stores = session.query(StoreStatus).all()
        total_laptops = session.query(func.count(Laptop.id)).scalar() or 0
        return {
            "stores": [
                {
                    "store": s.store,
                    "last_scraped": s.last_scraped.isoformat() if s.last_scraped else None,
                    "status": s.status,
                    "laptops_found": s.laptops_found,
                }
                for s in stores
            ],
            "total_laptops": total_laptops,
            "refresh_in_progress": refresh_in_progress,
        }


@app.get("/api/filters")
def get_filters():
    with Session(engine) as session:
        cpu_mans = sorted(set(
            r[0] for r in session.query(Laptop.cpu_manufacturer).distinct().filter(Laptop.cpu_manufacturer.isnot(None)).all()
        ))
        gpu_mans = sorted(set(
            r[0] for r in session.query(Laptop.gpu_manufacturer).distinct().filter(Laptop.gpu_manufacturer.isnot(None)).all()
        ))
        raw_gpu_models = [
            r[0] for r in session.query(Laptop.gpu_model).distinct().filter(Laptop.gpu_model.isnot(None)).all()
        ]
        gpu_models = sorted(set(filter(None, (clean_gpu_model(m) for m in raw_gpu_models))))
        panels = sorted(set(
            r[0] for r in session.query(Laptop.panel_type).distinct().filter(Laptop.panel_type.isnot(None)).all()
        ))
        all_names = [r[0] for r in session.query(Laptop.name).filter(Laptop.name.isnot(None)).all()]
        brands = sorted(set(filter(None, (extract_brand(n) for n in all_names))))

        all_vram = [extract_vram(r[0]) for r in session.query(Laptop.gpu_model).filter(Laptop.gpu_model.isnot(None)).all()]
        vram_values = sorted(set(v for v in all_vram if v is not None))
        categories = sorted(set(
            r[0] for r in session.query(Laptop.category).distinct().filter(Laptop.category.isnot(None)).all()
        ))

        return {
            "cpu_manufacturers": cpu_mans,
            "gpu_manufacturers": gpu_mans,
            "gpu_models": gpu_models,
            "brands": brands,
            "panel_types": panels,
            "vram_options": vram_values,
            "categories": categories,
        }


@app.post("/api/refresh/{store_name}")
async def trigger_refresh_store(store_name: str):
    global refresh_in_progress
    if refresh_in_progress:
        return JSONResponse({"message": "Refresh already in progress"}, status_code=409)
    refresh_in_progress = True
    asyncio.create_task(_do_refresh_store(store_name))
    return {"message": f"Refresh started for {store_name}"}


async def _do_refresh():
    global refresh_in_progress
    try:
        await manager.refresh_all()
    except Exception as e:
        logger.error(f"Refresh failed: {e}")
    finally:
        refresh_in_progress = False


async def _do_refresh_store(store_name: str):
    global refresh_in_progress
    try:
        ok = await manager.refresh_store(store_name)
        if not ok:
            logger.error(f"Store {store_name} not found")
    except Exception as e:
        logger.error(f"Refresh {store_name} failed: {e}")
    finally:
        refresh_in_progress = False


@app.get("/")
def index():
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
