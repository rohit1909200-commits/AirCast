"""Comprehensive End-to-End API Test Suite for AirCast."""
import datetime
import sys
import uuid
import requests

BASE_URL = "http://127.0.0.1:8000"

def log(msg, status="INFO"):
    print(f"[{status}] {msg}")

def test_api():
    session = requests.Session()
    
    # 1. Health & Root Check
    log("Checking API Root and Health...")
    r = session.get(f"{BASE_URL}/")
    assert r.status_code == 200, f"Root check failed: {r.status_code} - {r.text}"
    r = session.get(f"{BASE_URL}/health")
    assert r.status_code == 200, f"Health check failed: {r.status_code} - {r.text}"
    log("Health check passed: " + str(r.json()), "PASS")

    # 2. Auth Flow (Register, Login, Me)
    unique_id = uuid.uuid4().hex[:6]
    test_email = f"test_{unique_id}@example.com"
    test_password = "SecurePassword123!"
    log(f"Registering test user: {test_email}...")
    
    r = session.post(
        f"{BASE_URL}/api/auth/register",
        json={
            "full_name": "E2E Test User",
            "email": test_email,
            "password": test_password,
            "city": "Delhi"
        }
    )
    assert r.status_code == 201, f"Register failed: {r.status_code} - {r.text}"
    user_data = r.json()
    user_id = user_data["id"]
    log(f"Registered user ID: {user_id}", "PASS")

    log("Logging in...")
    r = session.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": test_email, "password": test_password}
    )
    assert r.status_code == 200, f"Login failed: {r.status_code} - {r.text}"
    token = r.json()["access_token"]
    session.headers.update({"Authorization": f"Bearer {token}"})
    log("Login token acquired", "PASS")

    log("Fetching /api/auth/me...")
    r = session.get(f"{BASE_URL}/api/auth/me")
    assert r.status_code == 200, f"Get me failed: {r.status_code} - {r.text}"
    assert r.json()["email"] == test_email
    log("Auth verified successfully", "PASS")

    # 3. Destinations & Coordinates
    log("Fetching destinations...")
    r = session.get(f"{BASE_URL}/api/destinations/")
    assert r.status_code == 200, f"Destinations failed: {r.status_code} - {r.text}"
    destinations = r.json()
    assert len(destinations) > 0, "No destinations returned"
    
    delhi = next((d for d in destinations if "delhi" in d["city"].lower()), None)
    panaji = next((d for d in destinations if "panaji" in d["city"].lower()), None)
    assert delhi is not None, "Delhi destination not found"
    assert delhi["latitude"] is not None and delhi["longitude"] is not None, f"Delhi coordinates are NULL: {delhi}"
    log(f"Delhi destination verified (ID {delhi['id']}, lat={delhi['latitude']}, lon={delhi['longitude']})", "PASS")
    
    # 4. Live AQI & Forecast (Open-Meteo)
    log(f"Testing Live AQI for Delhi (ID {delhi['id']})...")
    r = session.get(f"{BASE_URL}/api/aqi/{delhi['id']}/current")
    assert r.status_code == 200, f"Live AQI failed: {r.status_code} - {r.text}"
    aqi_current = r.json()
    assert "aqi_value" in aqi_current, f"Missing 'aqi_value' field: {aqi_current}"
    log(f"Live AQI result for Delhi: {aqi_current['aqi_value']} (Scale: {aqi_current.get('aqi_scale')})", "PASS")

    log(f"Testing AQI Forecast for Delhi (ID {delhi['id']})...")
    r = session.get(f"{BASE_URL}/api/aqi/{delhi['id']}/forecast")
    assert r.status_code == 200, f"AQI Forecast failed: {r.status_code} - {r.text}"
    aqi_forecast = r.json()
    assert isinstance(aqi_forecast, list) and len(aqi_forecast) > 0, f"Empty forecast: {aqi_forecast}"
    log(f"AQI forecast returned {len(aqi_forecast)} data points", "PASS")

    # 5. ML Multi-day Prediction
    log("Testing ML Multi-day prediction for Delhi...")
    start_time = datetime.datetime.now()
    r = session.post(
        f"{BASE_URL}/api/ml/predict/multi-day",
        json={
            "city": "Delhi",
            "start_date": "2026-12-01",
            "days": 4
        }
    )
    duration = (datetime.datetime.now() - start_time).total_seconds()
    assert r.status_code == 200, f"ML multi-day failed: {r.status_code} - {r.text}"
    ml_res = r.json()
    assert "forecasts" in ml_res and len(ml_res["forecasts"]) == 4, f"Unexpected ML response: {ml_res}"
    log(f"ML multi-day prediction succeeded in {duration:.2f}s with {len(ml_res['forecasts'])} days predicted", "PASS")

    # 6. Single-Day and Multi-Day Trip Creation
    today = datetime.date.today().isoformat()
    log(f"Testing same-day trip creation ({today} to {today})...")
    r = session.post(
        f"{BASE_URL}/api/trips/",
        json={
            "destination_id": delhi["id"],
            "start_date": today,
            "end_date": today,
            "travellers": 1,
            "budget": 2000.0,
            "travel_style": "budget"
        }
    )
    assert r.status_code == 201, f"Same day trip failed: {r.status_code} - {r.text}"
    day_trip = r.json()
    log(f"Same-day trip created successfully (ID {day_trip['id']})", "PASS")

    log("Testing multi-day trip creation...")
    tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    day_after = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
    r = session.post(
        f"{BASE_URL}/api/trips/",
        json={
            "destination_id": delhi["id"],
            "start_date": tomorrow,
            "end_date": day_after,
            "travellers": 2,
            "budget": 15000.0,
            "travel_style": "standard"
        }
    )
    assert r.status_code == 201, f"Multi-day trip failed: {r.status_code} - {r.text}"
    trip = r.json()
    trip_id = trip["id"]
    log(f"Multi-day trip created successfully (ID {trip_id})", "PASS")

    # 7. Itinerary Day & Activity
    log(f"Creating itinerary day for trip {trip_id}...")
    r = session.post(
        f"{BASE_URL}/api/itinerary/days",
        json={
            "trip_id": trip_id,
            "day_number": 1,
            "visit_date": tomorrow,
            "title": "Day 1 Exploration"
        }
    )
    assert r.status_code == 201, f"Create day failed: {r.status_code} - {r.text}"
    day = r.json()
    day_id = day["id"]
    log(f"Itinerary day created (ID {day_id})", "PASS")

    log(f"Adding itinerary item to day {day_id}...")
    r = session.post(
        f"{BASE_URL}/api/itinerary/items",
        json={
            "itinerary_day_id": day_id,
            "activity_name": "Visit India Gate",
            "sequence_number": 1,
            "start_time": "10:00:00",
            "end_time": "12:00:00",
            "notes": "Carry sunscreen and water",
            "estimated_cost": 250.0,
            "currency": "INR"
        }
    )
    assert r.status_code == 201, f"Create item failed: {r.status_code} - {r.text}"
    item = r.json()
    log(f"Itinerary item created (ID {item['id']})", "PASS")

    log(f"Fetching full itinerary for trip {trip_id}...")
    r = session.get(f"{BASE_URL}/api/itinerary/trips/{trip_id}/days")
    assert r.status_code == 200, f"Get itinerary days failed: {r.status_code} - {r.text}"
    days = r.json()
    assert len(days) >= 1
    log(f"Itinerary retrieved and verified ({len(days)} day(s))", "PASS")

    # 8. Trip Expenses & Auto-estimates
    log(f"Generating expense estimates for trip {trip_id}...")
    r = session.post(f"{BASE_URL}/api/expenses/trips/{trip_id}/generate-estimates")
    assert r.status_code == 200, f"Expense estimates failed: {r.status_code} - {r.text}"
    estimates = r.json()
    assert len(estimates) == 4, f"Expected 4 expense categories without shopping, got {len(estimates)}"
    assert all(e["category"].lower() != "shopping" for e in estimates), "Shopping should not be in generated estimates"
    log(f"Auto-generated {len(estimates)} expense estimates (Shopping cleanly excluded)", "PASS")

    log(f"Adding manual expense for trip {trip_id}...")
    r = session.post(
        f"{BASE_URL}/api/expenses/",
        json={
            "trip_id": trip_id,
            "category": "dining",
            "estimated_amount": 1200.0,
            "actual_amount": 1150.0,
            "currency": "INR",
            "description": "Dinner at Karim's"
        }
    )
    assert r.status_code == 201, f"Create expense failed: {r.status_code} - {r.text}"
    expense = r.json()
    log(f"Manual expense created (ID {expense['id']})", "PASS")

    log(f"Fetching expense summary for trip {trip_id}...")
    r = session.get(f"{BASE_URL}/api/expenses/trips/{trip_id}/summary")
    assert r.status_code == 200, f"Expense summary failed: {r.status_code} - {r.text}"
    summary = r.json()
    assert float(summary["total_estimated"]) > 0, f"Summary total estimate is zero: {summary}"
    log(f"Expense summary verified: Total Est = {summary['total_estimated']} {summary['currency']}, Total Act = {summary['total_actual']} {summary['currency']}, Total Expenses = {summary['total_expenses']}", "PASS")

    # 9. Clean up test trips
    log(f"Cleaning up test trips ({trip_id}, {day_trip['id']})...")
    r = session.delete(f"{BASE_URL}/api/trips/{trip_id}")
    assert r.status_code == 204, f"Delete trip failed: {r.status_code} - {r.text}"
    r = session.delete(f"{BASE_URL}/api/trips/{day_trip['id']}")
    assert r.status_code == 204, f"Delete day trip failed: {r.status_code} - {r.text}"
    log("Cleanup successful", "PASS")

    print("\n==========================================")
    print("ALL END-TO-END TESTS PASSED SUCCESSFULLY!")
    print("==========================================")

if __name__ == "__main__":
    try:
        test_api()
    except Exception as e:
        print(f"\n[FAIL] Test aborted with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
