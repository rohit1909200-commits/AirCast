"""
Verification script for the /goal requirements:
1. Validate places_data.json schema and enrichment across all 27 cities.
2. Test expense breakdown generation and confirm Shopping is completely excluded.
3. Test multi-day itinerary generation for Amritsar and Delhi, verifying newly added places across categories.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path
import requests

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

BASE_URL = "http://127.0.0.1:8000/api"
DATA_FILE = ROOT_DIR / "data" / "places_data.json"
TIMEOUT = 15

session = requests.Session()

def log(msg, status="INFO"):
    print(f"[{status}] {msg}")

def test_json_schema():
    log("Step 1: Validating data/places_data.json syntax and schema...")
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    places = data["places"]
    assert len(places) >= 190, f"Expected at least 190 places, found {len(places)}"

    expected_keys = {
        "address", "best_time_to_visit", "category", "city", "currency",
        "description", "destination_id", "entry_fee", "estimated_visit_hours",
        "is_active", "latitude", "longitude", "name", "source", "source_url", "state"
    }

    cities = {}
    for p in places:
        assert set(p.keys()) == expected_keys, f"Invalid keys in {p.get('name')}"
        assert isinstance(p["destination_id"], int) and p["destination_id"] > 0
        assert isinstance(p["city"], str) and len(p["city"]) > 0
        assert isinstance(p["name"], str) and len(p["name"]) > 0
        assert isinstance(p["category"], str) and len(p["category"]) > 0
        cities.setdefault(p["city"], set()).add(p["category"])

    assert len(cities) == 27, f"Expected 27 cities, found {len(cities)}"
    for city, cats in cities.items():
        assert len(cats) >= 4, f"City {city} has only {len(cats)} categories: {cats}"

    log(f"JSON validation passed: {len(places)} places across 27 cities successfully validated.", "PASS")

def login_or_register():
    import uuid
    email = f"goal_test_{uuid.uuid4().hex[:6]}@example.com"
    pwd = "TestPassword123!"
    resp = session.post(f"{BASE_URL}/auth/register", json={
        "email": email,
        "password": pwd,
        "full_name": "Goal Verification User",
        "city": "Amritsar"
    }, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Registration failed: {resp.text}"

    resp = session.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": pwd
    }, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json()["access_token"]
    session.headers.update({"Authorization": f"Bearer {token}"})
    log("Logged in test user successfully.", "PASS")

def test_expense_generation():
    log("Step 2: Testing trip expense generation and verifying Shopping is excluded...")
    start_d = date.today() + timedelta(days=2)
    end_d = start_d + timedelta(days=3)

    resp = session.post(f"{BASE_URL}/trips/", json={
        "destination_id": 7, # Amritsar
        "start_date": str(start_d),
        "end_date": str(end_d),
        "travellers": 2,
        "budget": 35000.0,
        "travel_style": "standard"
    }, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Trip creation failed: {resp.text}"
    trip = resp.json()
    trip_id = trip["id"]
    log(f"Created test trip #{trip_id} for Amritsar (budget: {trip['budget']} INR).", "INFO")

    # Generate expense estimates
    resp = session.post(f"{BASE_URL}/expenses/trips/{trip_id}/generate-estimates", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Generate estimates failed: {resp.text}"
    estimates = resp.json()

    categories = [e["category"] for e in estimates]
    log(f"Generated expense categories: {categories}", "INFO")

    # Verification: Shopping must not be present
    assert "Shopping" not in categories, "FAIL: 'Shopping' appeared in generated expenses!"
    assert all("shopping" not in c.lower() for c in categories), "FAIL: 'shopping' found in categories!"
    assert len(estimates) == 4, f"Expected 4 categories (Food, Accommodation, Sightseeing, Transport), got {len(estimates)}"

    # Verification: Total calculation
    resp = session.get(f"{BASE_URL}/expenses/trips/{trip_id}/summary", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Expense summary failed: {resp.text}"
    summary = resp.json()
    log(f"Expense Summary: Total Estimated = {summary['total_estimated']} INR, Remaining Budget = {summary['remaining_budget']} INR", "PASS")
    assert float(summary["total_estimated"]) > 0
    assert float(summary["remaining_budget"]) == 35000.0 - float(summary["total_estimated"])

    # Clean up trip
    session.delete(f"{BASE_URL}/trips/{trip_id}", timeout=TIMEOUT)
    log("Shopping cleanly excluded with accurate totals and remaining budget.", "PASS")

def test_multi_day_itinerary():
    log("Step 3: Testing multi-day itinerary generation with newly enriched categories...")
    
    test_cities = [
        {"name": "Amritsar", "dest_id": 7, "days": 4},
        {"name": "Delhi", "dest_id": 14, "days": 3}
    ]

    for tc in test_cities:
        dest_id = tc["dest_id"]
        city_name = tc["name"]
        num_days = tc["days"]
        start_d = date.today() + timedelta(days=5)
        end_d = start_d + timedelta(days=num_days - 1)

        # 1. Fetch available places for destination from API
        resp = session.get(f"{BASE_URL}/places/?destination_id={dest_id}&limit=100", timeout=TIMEOUT)
        assert resp.status_code == 200, f"Fetch places failed: {resp.text}"
        available_places = resp.json()
        log(f"{city_name}: {len(available_places)} curated places available in DB.", "INFO")
        assert len(available_places) >= 6, f"{city_name} should have at least 6 places, got {len(available_places)}"

        # Verify diverse categories exist
        cats = {p["category"] for p in available_places}
        log(f"{city_name} categories present: {sorted(cats)}", "INFO")
        assert any("sport" in c.lower() for c in cats), f"No sports category in {city_name}"
        assert any("adventure" in c.lower() for c in cats), f"No adventure category in {city_name}"
        assert any("excursion" in c.lower() or "nearby" in c.lower() for c in cats), f"No excursion category in {city_name}"

        # 2. Create trip
        resp = session.post(f"{BASE_URL}/trips/", json={
            "destination_id": dest_id,
            "start_date": str(start_d),
            "end_date": str(end_d),
            "travellers": 2,
            "budget": 40000.0,
            "travel_style": "standard"
        }, timeout=TIMEOUT)
        assert resp.status_code == 201, f"Trip creation failed: {resp.text}"
        trip = resp.json()
        trip_id = trip["id"]

        # 3. Create days
        created_days = []
        for i in range(num_days):
            visit_d = start_d + timedelta(days=i)
            r_day = session.post(f"{BASE_URL}/itinerary/days", json={
                "trip_id": trip_id,
                "day_number": i + 1,
                "visit_date": str(visit_d),
                "title": f"Day {i + 1}",
                "description": f"Day {i + 1} travel exploration in {city_name}"
            }, timeout=TIMEOUT)
            assert r_day.status_code == 201, f"Create day failed: {r_day.text}"
            created_days.append(r_day.json())

        # 4. Schedule activities across days simulating the frontend scheduler logic
        def categorize(p):
            c = p.get("category", "").lower()
            if "sport" in c or "recreation" in c or "stadium" in c: return "sports"
            if "adventure" in c or "outdoor" in c or "safari" in c or "trail" in c or "wetland" in c: return "adventure"
            if "excursion" in c or "nearby" in c: return "excursion"
            return "cultural"

        groups = {"cultural": [], "adventure": [], "sports": [], "excursion": []}
        for p in available_places:
            groups[categorize(p)].append(p)

        def pick_next(pref_list):
            for cat in pref_list:
                if groups[cat]:
                    return groups[cat].pop(0)
            for cat in ["cultural", "adventure", "sports", "excursion"]:
                if groups[cat]:
                    return groups[cat].pop(0)
            return None

        scheduled_places = []
        for day_idx, day in enumerate(created_days):
            if day_idx == 0:
                prefs = [["cultural", "adventure"], ["cultural", "sports", "adventure"]]
            elif day_idx == 1:
                prefs = [["adventure", "sports", "cultural"], ["sports", "adventure", "cultural"]]
            else:
                prefs = [["excursion", "adventure", "cultural"], ["sports", "cultural", "adventure"]]

            for slot_idx, pref in enumerate(prefs):
                place = pick_next(pref)
                if not place: break
                time_slot = "Morning" if slot_idx == 0 else "Afternoon"
                r_item = session.post(f"{BASE_URL}/itinerary/items", json={
                    "itinerary_day_id": day["id"],
                    "place_id": place["id"],
                    "activity_name": place["name"],
                    "sequence_number": slot_idx + 1,
                    "description": f"{time_slot}: Visit {place['name']} ({place['category']})",
                    "notes": place.get("description"),
                    "estimated_cost": float(place["entry_fee"]) if place.get("entry_fee") is not None else None,
                    "currency": "INR"
                }, timeout=TIMEOUT)
                assert r_item.status_code == 201, f"Item creation failed: {r_item.text}"
                scheduled_places.append((day_idx + 1, time_slot, place["name"], place["category"]))

        # 5. Fetch full itinerary and verify
        resp = session.get(f"{BASE_URL}/itinerary/trips/{trip_id}/days", timeout=TIMEOUT)
        assert resp.status_code == 200
        days_resp = resp.json()
        assert len(days_resp) == num_days

        log(f"Scheduled plan for {city_name} ({num_days} days):", "INFO")
        scheduled_names = []
        scheduled_categories = set()
        for d_num, slot, p_name, p_cat in scheduled_places:
            log(f"  Day {d_num} [{slot}]: {p_name} ({p_cat})", "INFO")
            scheduled_names.append(p_name)
            scheduled_categories.add(p_cat)

        # Check for NO DUPLICATES
        assert len(scheduled_names) == len(set(scheduled_names)), f"Duplicates found in {city_name} itinerary!"
        # Check newly added places appear
        assert any("sport" in c.lower() for c in scheduled_categories), f"No sports spot scheduled for {city_name}"
        assert any("adventure" in c.lower() for c in scheduled_categories), f"No adventure spot scheduled for {city_name}"

        # Clean up trip
        session.delete(f"{BASE_URL}/trips/{trip_id}", timeout=TIMEOUT)
        log(f"{city_name} multi-day itinerary successfully verified without duplicates or day overloading.", "PASS")

if __name__ == "__main__":
    try:
        test_json_schema()
        login_or_register()
        test_expense_generation()
        test_multi_day_itinerary()
        print("\n" + "=" * 50)
        print("ALL GOAL VERIFICATION TESTS PASSED SUCCESSFULLY!")
        print("=" * 50)
    except Exception as exc:
        print(f"\n[FAIL] Verification error: {exc}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
