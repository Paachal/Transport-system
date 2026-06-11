"""
Phase 2 Test Script — OpenRouteService
Run: python test_phase2.py
Make sure the server is running: uvicorn main:app --reload
"""

import httpx
import sys

BASE_URL = "http://localhost:8000"

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"


def ok(msg): print(f"{GREEN}✓ {msg}{RESET}")
def fail(msg): print(f"{RED}✗ {msg}{RESET}")
def info(msg): print(f"{YELLOW}→ {msg}{RESET}")
def header(msg): print(f"\n{BOLD}{msg}{RESET}\n{'─' * 50}")


def test_health():
    header("TEST 1: Health Check")
    r = httpx.get(f"{BASE_URL}/health")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    data = r.json()
    ok(f"Status: {data['status']}")


def test_post_routes():
    header("TEST 2: POST /routes — London Bridge → Trafalgar Square")
    payload = {
        "origin": "London Bridge, London",
        "destination": "Trafalgar Square, London",
        "mode": "transit",
        "preference": "fastest"
    }
    r = httpx.post(f"{BASE_URL}/routes", json=payload, timeout=30)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}\n{r.text}"
    data = r.json()

    ok(f"Total routes returned: {data['total_routes']}")
    assert data["total_routes"] >= 1

    for route in data["routes"]:
        label = "⭐ RECOMMENDED" if route["recommended"] else f"Route {route['route_index']}"
        print(f"\n  {label}")
        info(f"  Summary:    {route['summary']}")
        info(f"  Duration:   {route['duration_text']} ({route['duration_minutes']} min)")
        info(f"  Distance:   {route['distance_text']}")
        info(f"  Steps:      {route['steps_count']}")
        info(f"  Transfers:  {route['transfers_count']}")
        info(f"  Walking:    {route['walking_distance_text']}")
        info(f"  Score:      {route.get('score', 'N/A')}")
        info(f"  Polyline:   {'yes' if route.get('polyline') else 'none'}")
        if route["recommended"]:
            ok(f"  Reason: {route['reason']}")

    top = data["routes"][0]
    assert top["recommended"] is True
    assert top["reason"] is not None
    ok("Recommended flag and reason present on top route")


def test_preference_least_transfers():
    header("TEST 3: preference=least_transfers")
    payload = {
        "origin": "London Bridge, London",
        "destination": "Trafalgar Square, London",
        "mode": "transit",
        "preference": "least_transfers"
    }
    r = httpx.post(f"{BASE_URL}/routes", json=payload, timeout=30)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    data = r.json()
    top = data["routes"][0]
    ok(f"Top route: {top['transfers_count']} transfer(s) — {top['reason']}")


def test_preference_least_walking():
    header("TEST 4: preference=least_walking")
    payload = {
        "origin": "London Bridge, London",
        "destination": "Trafalgar Square, London",
        "mode": "transit",
        "preference": "least_walking"
    }
    r = httpx.post(f"{BASE_URL}/routes", json=payload, timeout=30)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    data = r.json()
    top = data["routes"][0]
    ok(f"Top route walks {top['walking_distance_text']} — {top['reason']}")


def test_invalid_origin():
    header("TEST 5: Invalid origin → expect 400/404")
    payload = {
        "origin": "xyzzy123notarealplace99999",
        "destination": "Trafalgar Square, London",
        "mode": "transit",
        "preference": "fastest"
    }
    r = httpx.post(f"{BASE_URL}/routes", json=payload, timeout=30)
    assert r.status_code in (400, 404), f"Expected 400 or 404, got {r.status_code}"
    ok(f"Correctly returned {r.status_code} for invalid origin")


def test_walking_mode():
    header("TEST 6: mode=walking")
    payload = {
        "origin": "London Bridge, London",
        "destination": "Trafalgar Square, London",
        "mode": "walking",
        "preference": "least_walking"
    }
    r = httpx.post(f"{BASE_URL}/routes", json=payload, timeout=30)
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"
    data = r.json()
    ok(f"Walking mode works — {data['total_routes']} route(s) returned")


if __name__ == "__main__":
    print(f"{BOLD}{'=' * 50}")
    print("  AI Transit Route Recommender — Phase 2 Tests")
    print(f"{'=' * 50}{RESET}")

    try:
        tests = [
            test_health,
            test_post_routes,
            test_preference_least_transfers,
            test_preference_least_walking,
            test_invalid_origin,
            test_walking_mode,
        ]
        for t in tests:
            t()

        print(f"\n{GREEN}{BOLD}All tests passed! ✓{RESET}\n")

    except AssertionError as e:
        print(f"\n{RED}{BOLD}Test failed: {e}{RESET}\n")
        sys.exit(1)
    except httpx.ConnectError:
        print(f"\n{RED}Could not connect. Run: uvicorn main:app --reload{RESET}\n")
        sys.exit(1)