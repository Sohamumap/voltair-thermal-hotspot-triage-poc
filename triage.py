"""Thermal hotspot triage for electrical inspections.

A drone or handheld IR survey produces a temperature per component (connector, breaker,
transformer bushing...). A hot component is only a problem relative to similar components
under similar load, so each reading is compared with the median of its comparison group
(same equipment type, same phase set). The temperature rise is mapped to NETA-style
severity bands and turned into prioritised work orders, adjusted for load at survey time."""
from statistics import median

# NETA MTS style delta-T between similar components under similar load
BANDS = [(15.0, 1, "major: repair immediately"), (4.0, 2, "probable deficiency: repair as time permits"),
         (1.0, 3, "possible deficiency: investigate")]
DUE_DAYS = {1: 2, 2: 30, 3: 90}


def classify(delta):
    for limit, pri, label in BANDS:
        if delta > limit:
            return pri, label
    return None, "normal"


def load_corrected(delta, load_pct, rated=100.0):
    """Rise scales roughly with the square of current; project to full rated load (capped at 4x)."""
    if load_pct <= 0:
        return delta
    return delta * min((rated / load_pct) ** 2, 4.0)


def triage(readings):
    groups = {}
    for r in readings:
        groups.setdefault(r["group"], []).append(r)
    orders = []
    for g, rs in groups.items():
        ref = median(x["temp_c"] for x in rs)
        for r in rs:
            delta = r["temp_c"] - ref
            corrected = load_corrected(delta, r.get("load_pct", 100))
            pri, label = classify(corrected)
            if pri:
                orders.append({"asset": r["asset"], "group": g, "temp_c": r["temp_c"], "reference_c": ref,
                               "delta_c": round(delta, 1), "at_full_load_c": round(corrected, 1),
                               "priority": pri, "action": label, "due_days": DUE_DAYS[pri]})
    return sorted(orders, key=lambda o: (o["priority"], -o["at_full_load_c"]))
