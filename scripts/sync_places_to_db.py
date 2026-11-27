import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.db.session import SessionLocal
from backend.models.place import Place

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "places_data.json"

def sync_places():
    db = SessionLocal()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)

        existing_records = db.query(Place).all()
        existing_keys = {
            (p.destination_id, p.name.strip().casefold())
            for p in existing_records
        }

        added = 0
        for item in data["places"]:
            key = (item["destination_id"], item["name"].strip().casefold())
            if key in existing_keys:
                continue

            place = Place(
                destination_id=item["destination_id"],
                name=item["name"],
                category=item["category"],
                description=item.get("description"),
                address=item.get("address"),
                latitude=item.get("latitude"),
                longitude=item.get("longitude"),
                entry_fee=item.get("entry_fee"),
                currency=item.get("currency") or "INR",
                best_time_to_visit=item.get("best_time_to_visit"),
                estimated_visit_hours=item.get("estimated_visit_hours"),
                source=item.get("source"),
                source_url=item.get("source_url"),
                is_active=item.get("is_active", True),
            )
            db.add(place)
            existing_keys.add(key)
            added += 1

        db.commit()
        total = db.query(Place).count()
        print(f"DATABASE SYNC COMPLETE: Added {added} new places. Total places in DB: {total}")
    except Exception as e:
        db.rollback()
        print(f"Database sync failed: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    sync_places()
