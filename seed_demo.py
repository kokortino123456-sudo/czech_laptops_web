"""Seed demo data for testing the UI"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from models import Laptop, StoreStatus
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime, timezone

DB_PATH = "laptops.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

demo_laptops = [
    {"store": "Alza", "url": "https://www.alza.cz/lenovo-thinkpad-x1", "name": "Lenovo ThinkPad X1 Carbon Gen 11", "price_czk": 42990, "cpu_manufacturer": "Intel", "cpu_model": "Core i7-1365U", "gpu_manufacturer": "Intel", "gpu_model": "Iris Xe Graphics", "ram_gb": 16, "panel_type": "IPS", "screen_size": '14.0"', "storage_gb": 512},
    {"store": "Alza", "url": "https://www.alza.cz/dell-xps-15", "name": "Dell XPS 15 9530", "price_czk": 55990, "cpu_manufacturer": "Intel", "cpu_model": "Core i7-13700H", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 4060", "ram_gb": 32, "panel_type": "OLED", "screen_size": '15.6"', "storage_gb": 1000},
    {"store": "Alza", "url": "https://www.alza.cz/asus-rog-zephyrus", "name": "ASUS ROG Zephyrus G16", "price_czk": 48990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 7 7840HS", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 4070", "ram_gb": 16, "panel_type": "IPS", "screen_size": '16.0"', "storage_gb": 512},
    {"store": "Allegro", "url": "https://allegro.cz/macbook-pro-14", "name": "Apple MacBook Pro 14\" M3 Pro", "price_czk": 57990, "cpu_manufacturer": "Apple", "cpu_model": "M3 Pro", "gpu_manufacturer": "Apple", "gpu_model": "M3 Pro 18-core", "ram_gb": 18, "panel_type": "IPS", "screen_size": '14.2"', "storage_gb": 512},
    {"store": "Allegro", "url": "https://allegro.cz/hp-spectre-x360", "name": "HP Spectre x360 16", "price_czk": 38990, "cpu_manufacturer": "Intel", "cpu_model": "Core i7-1355U", "gpu_manufacturer": "Intel", "gpu_model": "Iris Xe Graphics", "ram_gb": 16, "panel_type": "OLED", "screen_size": '16.0"', "storage_gb": 512},
    {"store": "Allegro", "url": "https://allegro.cz/acer-swift-3", "name": "Acer Swift 3 OLED", "price_czk": 22990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 5 7530U", "gpu_manufacturer": "AMD", "gpu_model": "Radeon Graphics", "ram_gb": 8, "panel_type": "OLED", "screen_size": '14.0"', "storage_gb": 256},
    {"store": "Allegro", "url": "https://allegro.cz/lenovo-legion-5", "name": "Lenovo Legion 5 Pro", "price_czk": 35990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 7 7745HX", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 4060", "ram_gb": 16, "panel_type": "IPS", "screen_size": '16.0"', "storage_gb": 512},
    {"store": "Datart", "url": "https://www.datart.cz/msi-stealth-14", "name": "MSI Stealth 14 Studio", "price_czk": 44990, "cpu_manufacturer": "Intel", "cpu_model": "Core i7-13700H", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 4070", "ram_gb": 32, "panel_type": "IPS", "screen_size": '14.0"', "storage_gb": 1000},
    {"store": "Datart", "url": "https://www.datart.cz/hp-pavilion-15", "name": "HP Pavilion 15", "price_czk": 15990, "cpu_manufacturer": "Intel", "cpu_model": "Core i5-1335U", "gpu_manufacturer": "Intel", "gpu_model": "UHD Graphics", "ram_gb": 8, "panel_type": "TN", "screen_size": '15.6"', "storage_gb": 256},
    {"store": "Datart", "url": "https://www.datart.cz/lenovo-thinkbook-16", "name": "Lenovo ThinkBook 16 G6", "price_czk": 19990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 5 7530U", "gpu_manufacturer": "AMD", "gpu_model": "Radeon Graphics", "ram_gb": 16, "panel_type": "IPS", "screen_size": '16.0"', "storage_gb": 512},
    {"store": "Datart", "url": "https://www.datart.cz/dell-inspiron-16", "name": "Dell Inspiron 16 5635", "price_czk": 17990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 5 7520U", "gpu_manufacturer": "AMD", "gpu_model": "Radeon Graphics", "ram_gb": 8, "panel_type": "VA", "screen_size": '16.0"', "storage_gb": 256},
    {"store": "Alza", "url": "https://www.alza.cz/msi-prestige-14", "name": "MSI Prestige 14 Evo", "price_czk": 28990, "cpu_manufacturer": "Intel", "cpu_model": "Core i5-1340P", "gpu_manufacturer": "Intel", "gpu_model": "Iris Xe Graphics", "ram_gb": 16, "panel_type": "IPS", "screen_size": '14.0"', "storage_gb": 512},
    {"store": "Datart", "url": "https://www.datart.cz/acer-nitro-5", "name": "Acer Nitro 5", "price_czk": 21990, "cpu_manufacturer": "Intel", "cpu_model": "Core i5-12450H", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 3050", "ram_gb": 16, "panel_type": "IPS", "screen_size": '15.6"', "storage_gb": 512},
    {"store": "Datart", "url": "https://www.datart.cz/asus-vivobook-15", "name": "ASUS VivoBook 15", "price_czk": 12990, "cpu_manufacturer": "Intel", "cpu_model": "Core i3-1315U", "gpu_manufacturer": "Intel", "gpu_model": "UHD Graphics", "ram_gb": 8, "panel_type": "TN", "screen_size": '15.6"', "storage_gb": 256},
    {"store": "Planeo", "url": "https://www.planeo.cz/notebooky/lenovo-thinkpad", "name": "Lenovo ThinkPad T14s Gen 4", "price_czk": 34990, "cpu_manufacturer": "AMD", "cpu_model": "Ryzen 7 7840U", "gpu_manufacturer": "AMD", "gpu_model": "Radeon 780M", "ram_gb": 32, "panel_type": "IPS", "screen_size": '14.0"', "storage_gb": 512},
    {"store": "Planeo", "url": "https://www.planeo.cz/notebooky/macbook-air", "name": "Apple MacBook Air 15\" M3", "price_czk": 37990, "cpu_manufacturer": "Apple", "cpu_model": "M3", "gpu_manufacturer": "Apple", "gpu_model": "M3 10-core", "ram_gb": 8, "panel_type": "IPS", "screen_size": '15.3"', "storage_gb": 256},
    {"store": "Smarty", "url": "https://www.smarty.cz/ASUS-Vivobook-Gaming-V16-4p245594", "name": "ASUS Vivobook Gaming V16 (V3607VH-RP096W) RTX 5050", "price_czk": 21990, "cpu_manufacturer": "Intel", "cpu_model": "Core 5", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 5050", "ram_gb": 16, "panel_type": "IPS", "screen_size": '16.0"', "storage_gb": 1000},
    {"store": "Smarty", "url": "https://www.smarty.cz/GIGABYTE-GAMING-A16-4p247199", "name": "GIGABYTE GAMING A16 RTX 5060", "price_czk": 23090, "cpu_manufacturer": "Intel", "cpu_model": "Core i7", "gpu_manufacturer": "NVIDIA", "gpu_model": "RTX 5060", "ram_gb": 16, "panel_type": "IPS", "screen_size": '16.0"', "storage_gb": 1000},
]

now = datetime.now(timezone.utc)

with Session(engine) as session:
    session.query(Laptop).delete()
    for data in demo_laptops:
        laptop = Laptop(**data, updated_at=now)
        session.add(laptop)
    for store in ["Alza", "Datart", "Planeo", "Smarty"]:
        ss = session.get(StoreStatus, store)
        if ss:
            ss.status = "ok"
            ss.last_scraped = now
            laptops_in_store = sum(1 for l in demo_laptops if l["store"] == store)
            ss.laptops_found = laptops_in_store
    session.commit()

print(f"Seeded {len(demo_laptops)} laptops")
