import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "places_data.json"

def validate():
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    assert "places" in data and len(data["places"]) >= 190
    expected_keys = {
        "address", "best_time_to_visit", "category", "city", "currency",
        "description", "destination_id", "entry_fee", "estimated_visit_hours",
        "is_active", "latitude", "longitude", "name", "source", "source_url", "state"
    }

    cities = {}
    for p in data["places"]:
        assert set(p.keys()) == expected_keys, f"Key mismatch: {p.get('name')}"
        assert isinstance(p["destination_id"], int), f"dest_id type error: {p.get('name')}"
        assert isinstance(p["city"], str) and len(p["city"]) > 0
        assert isinstance(p["name"], str) and len(p["name"]) > 0
        assert isinstance(p["category"], str) and len(p["category"]) > 0
        assert p["is_active"] is True
        
        cities.setdefault(p["city"], set()).add(p["category"])

    print(f"SCHEMA VALIDATION PASSED: {len(data['places'])} places across {len(cities)} cities verified successfully!")
    for city, cats in sorted(cities.items()):
        print(f"  - {city:20s}: {len([p for p in data['places'] if p['city'] == city])} places | Categories: {sorted(cats)}")

if __name__ == "__main__":
    validate()
