"""
Import AirCast city-wise places into the running FastAPI application.

Run from the AirCast project root:
    python scripts/import_places.py --email <email> --password <password>

Or set AIRCAST_TOKEN (or AIRCAST_EMAIL / AIRCAST_PASSWORD) in the environment.
The script uses POST /api/places/ and skips existing
(destination_id, case-insensitive place name) pairs. It does not delete or
update existing records.
"""
import argparse
import json
import os
import sys
from pathlib import Path

import requests

BASE_URL = "http://127.0.0.1:8000/api"
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "places_data.json"
TIMEOUT = 20


def resolve_headers(email: str | None, password: str | None) -> dict[str, str]:
    token = os.getenv("AIRCAST_TOKEN")
    if not token and email and password:
        resp = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": email, "password": password},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"} if token else {}


def main():
    parser = argparse.ArgumentParser(description="Import AirCast places dataset.")
    parser.add_argument("--email", default=os.getenv("AIRCAST_EMAIL"))
    parser.add_argument("--password", default=os.getenv("AIRCAST_PASSWORD"))
    args = parser.parse_args()

    if not DATA_FILE.exists():
        print(f"Dataset not found: {DATA_FILE}")
        return 1

    try:
        headers = resolve_headers(args.email, args.password)
        response = requests.get(f"{BASE_URL}/places/?limit=500", timeout=TIMEOUT)
        response.raise_for_status()
        existing = response.json()
    except requests.RequestException as exc:
        print(f"Could not connect to AirCast API at {BASE_URL}: {exc}")
        print("Make sure the FastAPI backend is running and credentials are valid.")
        return 1

    existing_keys = {
        (int(place["destination_id"]), place["name"].strip().casefold())
        for place in existing
    }

    with DATA_FILE.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    added = 0
    skipped = 0
    failed = 0

    for record in dataset["places"]:
        key = (int(record["destination_id"]), record["name"].strip().casefold())

        if key in existing_keys:
            print(f"SKIP   [{record['city']}] {record['name']} (already exists)")
            skipped += 1
            continue

        payload = {
            field: record[field]
            for field in (
                "destination_id", "name", "category", "description", "address",
                "latitude", "longitude", "entry_fee", "currency",
                "best_time_to_visit", "estimated_visit_hours", "source",
                "source_url", "is_active"
            )
        }

        try:
            result = requests.post(
                f"{BASE_URL}/places/",
                json=payload,
                headers=headers,
                timeout=TIMEOUT,
            )
            if result.status_code == 201:
                print(f"ADDED  [{record['city']}] {record['name']}")
                existing_keys.add(key)
                added += 1
            elif result.status_code == 409:
                print(f"SKIP   [{record['city']}] {record['name']} (duplicate)")
                existing_keys.add(key)
                skipped += 1
            else:
                print(
                    f"FAILED [{record['city']}] {record['name']}: "
                    f"{result.status_code} {result.text}"
                )
                failed += 1
        except requests.RequestException as exc:
            print(f"FAILED [{record['city']}] {record['name']}: {exc}")
            failed += 1

    print("\nImport summary")
    print(f"Added:   {added}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
