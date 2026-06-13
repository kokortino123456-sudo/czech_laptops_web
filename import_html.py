"""Import laptops from manually saved HTML files into the database."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from models import Laptop, StoreStatus
from scrapers.alza_html_parser import AlzaHTMLParser


def import_from_alza_html(filepath: str, db_path: str = "laptops.db"):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    parser = AlzaHTMLParser()
    laptops = parser.parse_html(html)
    print(f"Parsed {len(laptops)} laptops from {filepath}")

    if not laptops:
        return

    now = datetime.now(timezone.utc)
    engine = create_engine(f"sqlite:///{db_path}")
    with Session(engine) as session:
        old = session.query(Laptop).filter(Laptop.store == "Alza").all()
        old_urls = {l.url for l in old}
        new_urls = {l["url"] for l in laptops}
        urls_to_delete = old_urls - new_urls
        if urls_to_delete:
            deleted = session.query(Laptop).filter(
                Laptop.store == "Alza", Laptop.url.in_(urls_to_delete)
            ).delete(synchronize_session="fetch")
        for data in laptops:
            existing = session.query(Laptop).filter(Laptop.url == data["url"]).first()
            if existing:
                for key, value in data.items():
                    if key != "url" and value is not None:
                        setattr(existing, key, value)
                existing.updated_at = now
            else:
                laptop = Laptop(**data, updated_at=now)
                session.add(laptop)

        ss = session.get(StoreStatus, "Alza")
        if ss:
            total = session.query(Laptop).filter(Laptop.store == "Alza").count()
            ss.status = "ok"
            ss.last_scraped = now
            ss.laptops_found = total
        session.commit()

    print(f"Alza: {total} laptops in DB after import")


if __name__ == "__main__":
    import_args = sys.argv[1:]
    if import_args:
        if "alza" in import_args[0].lower():
            import_from_alza_html(import_args[0])
        else:
            print("Usage: py import_html.py <path-to-alza.html>")
    else:
        print("No file specified. Usage: py import_html.py <path-to-html-file>")
