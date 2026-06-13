import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import Laptop, StoreStatus, Base
from scrapers.alza import AlzaScraper
from scrapers.datart import DatartScraper
from scrapers.planeo import PlaneoScraper
from scrapers.smarty import SmartyScraper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScraperManager:
    def __init__(self, db_path="laptops.db"):
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.scrapers = [
            AlzaScraper(),
            DatartScraper(),
            PlaneoScraper(),
            SmartyScraper(),
        ]
        self._init_store_status()

    def _init_store_status(self):
        with Session(self.engine) as session:
            for scraper in self.scrapers:
                existing = session.get(StoreStatus, scraper.store_name)
                if not existing:
                    session.add(StoreStatus(store=scraper.store_name, status="pending"))
            session.commit()

    async def refresh_all(self):
        logger.info("Starting refresh of all stores")
        tasks = []
        for scraper in self.scrapers:
            tasks.append(self._scrape_store(scraper))
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Scraper {self.scrapers[i].store_name} failed: {result}")
        logger.info("Refresh complete")

    async def refresh_store(self, store_name: str):
        for scraper in self.scrapers:
            if scraper.store_name.lower() == store_name.lower():
                await self._scrape_store(scraper)
                return True
        return False

    async def _scrape_store(self, scraper):
        store_name = scraper.store_name
        logger.info(f"Scraping {store_name}...")
        try:
            self._update_status(store_name, "scraping")
            laptops = await scraper.scrape()
            self._save_laptops(store_name, laptops)
            self._update_status(store_name, "ok", len(laptops))
            logger.info(f"{store_name}: {len(laptops)} laptops found")
        except Exception as e:
            logger.error(f"{store_name} error: {e}")
            self._update_status(store_name, "error")
            raise

    def _save_laptops(self, store: str, laptops: list[dict]):
        now = datetime.now(timezone.utc)
        with Session(self.engine) as session:
            old = session.query(Laptop).filter(Laptop.store == store).all()
            old_urls = {l.url for l in old}
            new_urls = {l["url"] for l in laptops}
            urls_to_delete = old_urls - new_urls
            if urls_to_delete:
                session.query(Laptop).filter(
                    Laptop.store == store, Laptop.url.in_(urls_to_delete)
                ).delete(synchronize_session="fetch")
            for data in laptops:
                existing = (
                    session.query(Laptop)
                    .filter(Laptop.url == data["url"])
                    .first()
                )
                if existing:
                    for key, value in data.items():
                        if key != "url" and value is not None:
                            setattr(existing, key, value)
                    existing.updated_at = now
                else:
                    laptop = Laptop(**data, updated_at=now)
                    session.add(laptop)
            session.commit()

    def _update_status(self, store: str, status: str, count: int = 0):
        now = datetime.now(timezone.utc)
        with Session(self.engine) as session:
            ss = session.get(StoreStatus, store)
            if ss:
                ss.status = status
                ss.last_scraped = now if status in ("ok", "error") else ss.last_scraped
                ss.laptops_found = count if status == "ok" else ss.laptops_found
                session.commit()
