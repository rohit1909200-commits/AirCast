import datetime
import os
import sys
import uuid
import requests

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    print("=================================================================")
    print("RUNNING TRAVELER COUNT, CORS, DASHBOARD & ML VERIFICATION")
    print("=================================================================")

    session = requests.Session()

    # 1. Test CORS Origin Headers
    print("\n[TEST 1] Testing CORS Origin Regex with Live Server port 5500 & 5501...")
    res = session.options(
        f"{BASE_URL}/api/trips/",
        headers={
            "Origin": "http://127.0.0.1:5500",
            "Access-Control-Request-Method": "GET"
        }
    )
    assert res.headers.get("access-control-allow-origin") == "http://127.0.0.1:5500", f"CORS failed for 5500: {res.headers}"

    res = session.options(
        f"{BASE_URL}/api/trips/",
        headers={
            "Origin": "http://localhost:5501",
            "Access-Control-Request-Method": "GET"
        }
    )
    assert res.headers.get("access-control-allow-origin") == "http://localhost:5501", f"CORS failed for 5501: {res.headers}"
    print("✓ CORS regex dynamically accepts arbitrary localhost / 127.0.0.1 ports!")

    # 2. Register & Login User
    uid = uuid.uuid4().hex[:6]
    test_email = f"traveller_user_{uid}@example.com"
    pw = "StrongPass123!"
    reg = session.post(
        f"{BASE_URL}/api/auth/register",
        json={
            "full_name": "Traveler Tester",
            "email": test_email,
            "password": pw,
            "city": "Delhi"
        }
    )
    assert reg.status_code == 201, f"Registration failed: {reg.status_code} - {reg.text}"

    login_res = session.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": test_email, "password": pw}
    )
    assert login_res.status_code == 200, f"Login failed: {login_res.status_code} - {login_res.text}"
    token = login_res.json()["access_token"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 3. Fetch Destinations
    dests_res = session.get(f"{BASE_URL}/api/destinations/?limit=10", headers=headers)
    assert dests_res.status_code == 200
    dests = dests_res.json()
    dest = dests[0]
    dest_id = dest["id"]
    city_name = dest["city"]

    # 4. Create Trip with dynamic traveler count = 4
    print(f"\n[TEST 2] Creating Trip with dynamic traveler count = 4 for {city_name} (dest_id={dest_id})...")
    payload = {
        "destination_id": dest_id,
        "start_date": "2026-11-26",
        "end_date": "2026-11-29",
        "travellers": 4,
        "budget": 35000,
        "travel_style": "standard",
        "expense_categories": ["food", "accommodation", "places", "transportation"]
    }
    create_res = session.post(f"{BASE_URL}/api/trips/", json=payload, headers=headers)
    assert create_res.status_code == 201, f"Create trip failed: {create_res.status_code} {create_res.text}"
    trip_data = create_res.json()
    assert trip_data["travellers"] == 4, f"Expected travellers=4, got {trip_data['travellers']}"
    print(f"✓ Trip created with id={trip_data['id']} and exact travellers={trip_data['travellers']}!")

    # 5. Test Trip Retrieval (Dashboard fetch)
    print("\n[TEST 3] Testing Dashboard Trip Fetch (GET /api/trips/)...")
    get_res = session.get(f"{BASE_URL}/api/trips/", headers=headers)
    assert get_res.status_code == 200, f"Get trips failed: {get_res.status_code} {get_res.text}"
    user_trips = get_res.json()
    assert isinstance(user_trips, list), "Expected list of trips"
    assert len(user_trips) >= 1, "User should have at least 1 trip"
    found = next((t for t in user_trips if t["id"] == trip_data["id"]), None)
    assert found is not None, "Created trip not returned in user trips"
    assert found["travellers"] == 4
    print(f"✓ Dashboard fetch successfully returned {len(user_trips)} user trips with matching traveler count ({found['travellers']})!")

    # 6. Test Expense Estimates generation (Confirm Shopping is NOT generated)
    print("\n[TEST 4] Testing Expense Estimates generation (verifying shopping category is absent)...")
    gen_exp = session.post(f"{BASE_URL}/api/expenses/trips/{trip_data['id']}/generate-estimates", headers=headers)
    assert gen_exp.status_code == 200, f"Expense estimate gen failed: {gen_exp.status_code} {gen_exp.text}"
    exp_list = session.get(f"{BASE_URL}/api/expenses/trips/{trip_data['id']}", headers=headers).json()
    categories = [e["category"].lower() for e in exp_list]
    assert "shopping" not in categories, f"Shopping category found in expenses: {categories}"
    print(f"✓ Expense estimates generated cleanly without shopping! Categories: {categories}")

    # 7. Test ML Multi-day Prediction Endpoint (Both Authenticated & Public Guest)
    print(f"\n[TEST 5] Testing ML Multi-day Prediction for city='{city_name}' (Authenticated)...")
    ml_res = session.post(
        f"{BASE_URL}/api/ml/predict/multi-day",
        json={
            "city": city_name,
            "start_date": "2026-11-26",
            "days": 4
        },
        headers=headers
    )
    assert ml_res.status_code == 200, f"ML multi-day prediction failed: {ml_res.status_code} {ml_res.text}"
    ml_data = ml_res.json()
    assert "forecasts" in ml_data, "No forecasts in ML response"
    assert len(ml_data["forecasts"]) == 4, f"Expected 4 forecast days, got {len(ml_data['forecasts'])}"
    sample_day = ml_data["forecasts"][0]
    assert "random_forest" in sample_day and "xgboost" in sample_day and "estimated_aqi" in sample_day
    print(f"✓ ML synthesis successfully generated 4-day forecast for {city_name}!")
    print(f"  Day 1: Est AQI={sample_day['estimated_aqi']} ({sample_day['aqi_category']}) | RF={sample_day['random_forest']} | XGB={sample_day['xgboost']}")

    print(f"\n[TEST 6] Testing ML Multi-day Prediction for Guest/Unauthenticated Explorer...")
    guest_res = requests.post(
        f"{BASE_URL}/api/ml/predict/multi-day",
        json={
            "city": city_name,
            "start_date": "2026-11-26",
            "days": 3
        }
    )
    assert guest_res.status_code == 200, f"Guest ML multi-day prediction failed: {guest_res.status_code} {guest_res.text}"
    guest_data = guest_res.json()
    assert len(guest_data["forecasts"]) == 3
    print(f"✓ Guest ML exploration succeeded without 401 error!")

    print("\n=================================================================")
    print("ALL TESTS PASSED WITH 100% SUCCESS!")
    print("=================================================================")

if __name__ == "__main__":
    run_tests()
