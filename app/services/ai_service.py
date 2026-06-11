from typing import List
from app.models.route import RouteOption, Preference


def score_and_rank_routes(routes: List[RouteOption], preference: str) -> List[RouteOption]:
    """Score, rank and annotate routes based on user preference."""
    if not routes:
        return routes

    # Single route — auto recommend
    if len(routes) == 1:
        routes[0].recommended = True
        routes[0].score = 1.0
        routes[0].confidence = 1.0
        routes[0].reason = _build_reason(routes[0], preference, routes)
        return routes

    durations = [r.duration_minutes for r in routes]
    transfers = [r.transfers_count for r in routes]
    walking = [r.walking_distance_meters for r in routes]

    max_dur = max(durations) or 1
    max_trans = max(transfers) or 1
    max_walk = max(walking) or 1

    min_dur = min(durations)
    min_trans = min(transfers)
    min_walk = min(walking)

    # Only score on dimensions that actually differ across routes
    dur_varies = (max_dur - min_dur) > 0.5        # more than 30 seconds difference
    trans_varies = (max_trans - min_trans) > 0
    walk_varies = (max_walk - min_walk) > 10       # more than 10 meters difference

    for route in routes:
        norm_duration = route.duration_minutes / max_dur
        norm_transfers = route.transfers_count / max_trans
        norm_walking = route.walking_distance_meters / max_walk

        if preference == Preference.fastest:
            score = (
                ((1 - norm_duration) * 0.70 if dur_varies else 0.70)
                + ((1 - norm_transfers) * 0.20 if trans_varies else 0.20)
                + ((1 - norm_walking) * 0.10 if walk_varies else 0.10)
            )

        elif preference == Preference.least_transfers:
            score = (
                ((1 - norm_transfers) * 0.70 if trans_varies else 0.70)
                + ((1 - norm_walking) * 0.20 if walk_varies else 0.20)
                + ((1 - norm_duration) * 0.10 if dur_varies else 0.10)
            )

        elif preference == Preference.least_walking:
            score = (
                ((1 - norm_walking) * 0.70 if walk_varies else 0.70)
                + ((1 - norm_duration) * 0.20 if dur_varies else 0.20)
                + ((1 - norm_transfers) * 0.10 if trans_varies else 0.10)
            )

        elif preference == Preference.balanced:
            # Equal weight across all three dimensions
            dur_score = (1 - norm_duration) if dur_varies else 1.0
            trans_score = (1 - norm_transfers) if trans_varies else 1.0
            walk_score = (1 - norm_walking) if walk_varies else 1.0
            score = round((dur_score + trans_score + walk_score) / 3, 4)

        else:
            score = round(1 - norm_duration, 4)

        route.score = round(score, 4)

    # Sort descending by score
    routes.sort(key=lambda r: r.score, reverse=True)

    # Calculate confidence — how much better is top vs second?
    top_score = routes[0].score
    second_score = routes[1].score if len(routes) > 1 else 0
    score_gap = top_score - second_score

    # Confidence: 0.0 (no difference) → 1.0 (vastly better)
    # Gap of 0.2+ = very confident, normalized to max 1.0
    confidence = round(min(score_gap / 0.2, 1.0), 4)

    # Annotate all routes
    for i, route in enumerate(routes):
        route.recommended = i == 0
        if i == 0:
            route.confidence = confidence
            route.reason = _build_reason(route, preference, routes)
        else:
            route.confidence = None

    return routes


def _build_reason(top: RouteOption, preference: str, all_routes: List[RouteOption]) -> str:
    """Build a specific, data-driven reason string for the recommended route."""
    others = [r for r in all_routes if r.route_index != top.route_index]

    if preference == Preference.fastest:
        if not others:
            return f"Only available route at {top.duration_text}."
        slowest = max(others, key=lambda r: r.duration_minutes)
        saved = round(slowest.duration_minutes - top.duration_minutes)
        if saved <= 0:
            return f"Fastest route at {top.duration_text} with fewest transfers."
        return (
            f"Fastest route at {top.duration_text}, saving up to {saved} min "
            f"compared to other options."
        )

    elif preference == Preference.least_transfers:
        if top.transfers_count == 0:
            return "Direct route with no transfers — most comfortable option."
        if not others:
            return f"Least transfers with {top.transfers_count} connection(s)."
        most_transfers = max(others, key=lambda r: r.transfers_count)
        diff = most_transfers.transfers_count - top.transfers_count
        if diff <= 0:
            return (
                f"Tied for fewest transfers ({top.transfers_count}) "
                f"but fastest at {top.duration_text}."
            )
        return (
            f"Fewest transfers ({top.transfers_count}), saving "
            f"{diff} transfer(s) vs other routes."
        )

    elif preference == Preference.least_walking:
        if not others:
            return f"Least walking at {top.walking_distance_text}."
        most_walk = max(others, key=lambda r: r.walking_distance_meters)
        saved_m = int(most_walk.walking_distance_meters - top.walking_distance_meters)
        if saved_m <= 0:
            return (
                f"Tied for least walking ({top.walking_distance_text}) "
                f"but fastest at {top.duration_text}."
            )
        return (
            f"Least walking at {top.walking_distance_text}, "
            f"saving ~{saved_m}m vs other options."
        )

    elif preference == Preference.balanced:
        parts = []
        if others:
            fastest = min(all_routes, key=lambda r: r.duration_minutes)
            least_walk = min(all_routes, key=lambda r: r.walking_distance_meters)
            least_trans = min(all_routes, key=lambda r: r.transfers_count)

            if fastest.route_index == top.route_index:
                parts.append(f"fastest at {top.duration_text}")
            if least_walk.route_index == top.route_index:
                parts.append(f"least walking ({top.walking_distance_text})")
            if least_trans.route_index == top.route_index:
                parts.append(f"fewest transfers ({top.transfers_count})")

        if parts:
            return f"Best overall balance — {', '.join(parts)}."
        return (
            f"Best balance of speed ({top.duration_text}), "
            f"walking ({top.walking_distance_text}), "
            f"and transfers ({top.transfers_count})."
        )

    return "Best overall route based on your preference."