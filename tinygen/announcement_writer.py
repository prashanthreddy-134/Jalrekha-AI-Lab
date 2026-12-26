"""Timetable-grounded announcement writer.

This is a constrained template writer, not an LLM. It only announces scheduled
departures present in the supplied synthetic timetable. It deliberately refuses
delay/cancellation/emergency claims because the static timetable cannot verify them.
"""
import re
import random
from .ngram import normalise_time


UNSUPPORTED_TERMS = re.compile(r"\b(delay(?:ed)?|cancel(?:led|ed|lation)?|emergency|accident|closed|suspend(?:ed|sion)?)\b", re.I)


def _normalise_destination(value):
    return re.sub(r"\s+ghat$", "", value.strip().lower())


def generate_grounded_announcement(prompt, facts, rng=None, max_words=35):
    """Create a short departure announcement using one matching timetable row.

    Prompt may constrain route (R1-R6), destination, origin or departure time.
    If a constraint cannot be satisfied exactly, raise ValueError rather than
    inventing a timetable claim. Only Daily rows are used because the dashboard
    has no service-date selector.
    """
    prompt = (prompt or "").strip()
    if UNSUPPORTED_TERMS.search(prompt):
        raise ValueError("This writer only supports scheduled-departure announcements. Delay, cancellation and emergency updates require verified live operational information.")

    pool = [dict(row) for row in facts if str(row.get("days", "Daily")).lower() == "daily"]
    if not pool:
        raise ValueError("No daily departures are available in the timetable.")

    route_match = re.search(r"\bR([1-6])\b", prompt, re.I)
    if route_match:
        route = "R" + route_match.group(1)
        pool = [r for r in pool if r.get("route", "").upper() == route]

    # Match known ghat names, longest first, against either origin or destination.
    names = sorted({str(r.get(k, "")) for r in pool for k in ("from_ghat", "to_ghat")}, key=len, reverse=True)
    lower_prompt = prompt.lower()
    matched_ghat = next((name for name in names if name.lower() in lower_prompt), None)
    if matched_ghat:
        destination_matches = [r for r in pool if r.get("to_ghat", "").lower() == matched_ghat.lower()]
        origin_matches = [r for r in pool if r.get("from_ghat", "").lower() == matched_ghat.lower()]
        from_pattern = re.compile(r"\bfrom\s+" + re.escape(matched_ghat.lower()) + r"\b")
        to_pattern = re.compile(r"\b(?:to|for)\s+" + re.escape(matched_ghat.lower()) + r"\b")
        if from_pattern.search(lower_prompt):
            pool = origin_matches
        elif to_pattern.search(lower_prompt) or destination_matches:
            pool = destination_matches
        else:
            pool = destination_matches or origin_matches

    time_match = re.search(r"(?<!\d)(\d{1,2}[:.]\d{2}(?:\s*(?:am|pm))?)(?!\w)", prompt, re.I)
    if time_match:
        wanted = normalise_time(time_match.group(1).lower())
        pool = [r for r in pool if r.get("depart") == wanted]

    if not pool:
        raise ValueError("No daily timetable departure matches the route, ghat or time in your prompt. Check the timetable and try an exact valid combination.")

    rng = rng or random.Random()
    row = rng.choice(pool)
    destination = _normalise_destination(row["to_ghat"]).title()
    origin = _normalise_destination(row["from_ghat"])
    base = f"Attention: ferry to {destination} ghat departs at {row['depart']} from jetty {row['jetty']}."
    compact = f"Ferry to {destination} ghat departs at {row['depart']}, jetty {row['jetty']}."
    vessel = f" Vessel: {row['vessel']}."
    extra = " Please proceed to the boarding area."

    # Never cut a sentence mid-way to satisfy the requested word limit.
    candidates = [base + vessel + extra, base + vessel, base, compact]
    selected = next((text for text in candidates if len(text.split()) <= max_words), None)
    if selected is None:
        raise ValueError("The selected word limit is too short for a complete timetable announcement. Increase it to at least 10 words.")
    return {
        "text": selected,
        "departure": row["depart"],
        "from": row["from_ghat"],
        "to": row["to_ghat"],
        "route": row.get("route"),
        "jetty": row["jetty"],
        "vessel": row["vessel"],
        "days": row.get("days", "Daily"),
        "departure_id": row.get("departure_id"),
        "word_count": len(selected.split()),
    }
