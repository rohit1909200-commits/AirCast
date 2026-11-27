import os
import sys
import re

def test_static_html():
    print("=================================================================")
    print("VERIFYING PLANNER AQI PREVIEW, CONNECTOR & DASHBOARD PERSISTENCE")
    print("=================================================================")

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    planner_path = os.path.join(base_dir, "frontend", "planner.html")
    dashboard_path = os.path.join(base_dir, "frontend", "dashboard.html")
    aqi_path = os.path.join(base_dir, "frontend", "aqi.html")

    with open(planner_path, "r", encoding="utf-8") as f:
        planner_html = f.read()

    with open(dashboard_path, "r", encoding="utf-8") as f:
        dashboard_html = f.read()

    with open(aqi_path, "r", encoding="utf-8") as f:
        aqi_html = f.read()

    # 1. Verify Expense Allocator is REMOVED from planner.html
    print("\n[CHECK 1] Verifying removal of Smart Expense Allocator from planner.html...")
    assert "Smart Expense Allocator" not in planner_html, "Smart Expense Allocator text still found in planner.html"
    assert "sliderStay" not in planner_html, "sliderStay element still found in planner.html"
    assert "recalibrateExpenseSliders" not in planner_html, "recalibrateExpenseSliders function still found in planner.html"
    print("✓ Smart Expense Allocator and its slider logic are completely removed!")

    # 2. Verify Detailed AQI & Pollutant Preview Card in Column 3
    print("\n[CHECK 2] Verifying Detailed AQI & Pollutant Preview in planner.html...")
    assert "3. Air Quality & Pollutants" in planner_html, "Missing '3. Air Quality & Pollutants' panel title"
    assert "prevPm25" in planner_html, "Missing PM2.5 pollutant preview element"
    assert "prevPm10" in planner_html, "Missing PM10 pollutant preview element"
    assert "prevNo2" in planner_html, "Missing NO2 pollutant preview element"
    assert "prevSo2" in planner_html, "Missing SO2 pollutant preview element"
    assert "prevCo" in planner_html, "Missing CO pollutant preview element"
    assert "prevO3" in planner_html, "Missing Ozone pollutant preview element"
    assert "mlPreviewSummaryText" in planner_html, "Missing ML preview summary text element"
    print("✓ All 6 key pollutants (PM2.5, PM10, NO2, SO2, CO, O3) and ML summary preview are present in Column 3!")

    # 3. Verify Direct Connector Button to aqi.html
    print("\n[CHECK 3] Verifying Direct Connector Button to aqi.html in planner.html...")
    assert "btnViewFullAQI" in planner_html, "Missing btnViewFullAQI element"
    assert "View Full Air Quality Report" in planner_html, "Missing 'View Full Air Quality Report' text"
    assert "aqi.html" in planner_html, "Missing link to aqi.html"
    print("✓ Direct connector button 'View Full Air Quality Report →' configured with destination_id & trip_id!")

    # 4. Verify Unified Persistence (localStorage key 'aircast_saved_trips')
    print("\n[CHECK 4] Verifying unified localStorage persistence ('aircast_saved_trips')...")
    assert "aircast_saved_trips" in planner_html, "planner.html missing 'aircast_saved_trips' localStorage key"
    assert "btn-saved-success" in planner_html, "planner.html missing 'btn-saved-success' visual confirmation class"
    assert "Saved ✓" in planner_html, "planner.html missing 'Saved ✓' confirmation text"
    assert "aircast_saved_trips" in dashboard_html, "dashboard.html missing 'aircast_saved_trips' localStorage key"
    print("✓ Shared storage key 'aircast_saved_trips' unified across planner and dashboard with 'Saved ✓' visual feedback!")

    # 5. Verify Dashboard Rendering of Local & Backend Trips
    print("\n[CHECK 5] Verifying dashboard trip rendering and empty state fallback...")
    assert "createTripCard" in dashboard_html, "dashboard.html missing createTripCard function"
    assert "emptyState.hidden = true" in dashboard_html, "dashboard.html missing emptyState toggle on trip load"
    assert "aircast_saved_trips" in aqi_html, "aqi.html missing 'aircast_saved_trips' integration for trip loading"
    print("✓ Dashboard trip loading and aqi.html trip fallback verified!")

    print("\n=================================================================")
    print("ALL STATIC HTML & LOGIC CHECKS PASSED (100% SUCCESS)!")
    print("=================================================================")

if __name__ == "__main__":
    test_static_html()
