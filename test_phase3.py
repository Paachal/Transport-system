"""
Phase 3 Test Script — AI Recommendation Layer
Run: python test_phase3.py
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
def info(msg): print(f"{YELLOW}→ {msg}{RESET}")
def header(msg): print(f"\n{BOLD}{msg}{RESET}\n{'─' * 50}")

ORIGIN = "London Bridge, London"
DEST = "Trafalgar Square, London"


def post_routes(preference: str) -> dict:
    r = httpx.post(
        f"{BASE_URL}/routes",
        json={"origin": ORIGIN, "destination": DEST, "mode": "walking", "preference": preference},
        timeout=30,
    )
    assert r.status_code == 200, f"Expected 200, got {r.status_code}\n{r.text}"
    return r.json()


def test_fastest():
    header("TEST 1: preference=fastest")
    data = post_routes("fastest")
    routes = data["routes"]
    top = routes[0]

    assert top["recommended"] is True, "Top route must be recommended"
    assert top["score"] is not None, "Score must be present"
    assert top["reason"] is not None, "Reason must be present"
    assert top["confidence"] is not None, "Confidence must be present"

    # Top route should have shortest or equal duration
    for r in routes[1:]:
        assert top["duration_minutes"] <= r["duration_minutes"] + 1, \
            "Fastest preference should pick shortest duration"

    ok(f"Top route: {top['duration_text']} | score={top['score']} | confidence={top['confidence']}")
    ok(f"Reason: {top['reason']}")


def test_least_transfers():
    header("TEST 2: preference=least_transfers")
    data = post_routes("least_transfers")
    top = data["routes"][0]

    assert top["recommended"] is True
    assert top["reason"] is not None

    # Should have min or equal transfers
    min_trans = min(r["transfers_count"] for r in data["routes"])
    assert top["transfers_count"] == min_trans, \
        f"Expected {min_trans} transfers, got {top['transfers_count']}"

    ok(f"Top route: {top['transfers_count']} transfers | score={top['score']}")
    ok(f"Reason: {top['reason']}")


def test_least_walking():
    header("TEST 3: preference=least_walking")
    data = post_routes("least_walking")
    top = data["routes"][0]

    assert top["recommended"] is True
    assert top["reason"] is not None

    min_walk = min(r["walking_distance_meters"] for r in data["routes"])
    assert top["walking_distance_meters"] == min_walk, \
        f"Expected {min_walk}m walking, got {top['walking_distance_meters']}m"

    ok(f"Top route: {top['walking_distance_text']} walking | score={top['score']}")
    ok(f"Reason: {top['reason']}")


def test_balanced():
    header("TEST 4: preference=balanced")
    data = post_routes("balanced")
    top = data["routes"][0]

    assert top["recommended"] is True
    assert top["score"] is not None
    assert top["reason"] is not None

    ok(f"Top route: {top['duration_text']} | score={top['score']}")
    ok(f"Reason: {top['reason']}")


def test_scores_descending():
    header("TEST 5: Scores are in descending order")
    data = post_routes("fastest")
    scores = [r["score"] for r in data["routes"]]
    assert scores == sorted(scores, reverse=True), \
        f"Scores not descending: {scores}"
    ok(f"Scores correctly ordered: {scores}")


def test_only_one_recommended():
    header("TEST 6: Only one route is marked recommended")
    data = post_routes("balanced")
    recommended = [r for r in data["routes"] if r["recommended"]]
    assert len(recommended) == 1, \
        f"Expected 1 recommended route, got {len(recommended)}"
    ok(f"Exactly 1 recommended route out of {data['total_routes']}")


def test_confidence_range():
    header("TEST 7: Confidence score is between 0 and 1")
    data = post_routes("fastest")
    top = data["routes"][0]
    assert 0.0 <= top["confidence"] <= 1.0, \
        f"Confidence out of range: {top['confidence']}"
    ok(f"Confidence={top['confidence']} (valid range 0.0–1.0)")


def test_all_preferences_print():
    header("TEST 8: All preferences — full comparison table")
    for pref in ["fastest", "least_transfers", "least_walking", "balanced"]:
        data = post_routes(pref)
        top = data["routes"][0]
        info(
            f"[{pref:20}] → Route {top['route_index']} | "
            f"{top['duration_text']:8} | "
            f"{top['transfers_count']} transfers | "
            f"{top['walking_distance_text']:8} | "
            f"score={top['score']} | conf={top['confidence']}"
        )
    ok("All preferences returned valid results")


if __name__ == "__main__":
    print(f"{BOLD}{'=' * 50}")
    print("  AI Transit Route Recommender — Phase 3 Tests")
    print(f"{'=' * 50}{RESET}")

    try:
        tests = [
            test_fastest,
            test_least_transfers,
            test_least_walking,
            test_balanced,
            test_scores_descending,
            test_only_one_recommended,
            test_confidence_range,
            test_all_preferences_print,
        ]
        for t in tests:
            t()

        print(f"\n{GREEN}{BOLD}All Phase 3 tests passed! ✓{RESET}\n")

    except AssertionError as e:
        print(f"\n{RED}{BOLD}Test failed: {e}{RESET}\n")
        sys.exit(1)
    except httpx.ConnectError:
        print(f"\n{RED}Could not connect. Run: uvicorn main:app --reload{RESET}\n")
        sys.exit(1)