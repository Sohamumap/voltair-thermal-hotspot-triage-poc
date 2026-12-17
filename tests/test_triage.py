from triage import classify, load_corrected, triage

def test_bands():
    assert classify(20)[0] == 1 and classify(10)[0] == 2 and classify(2)[0] == 3 and classify(0.5)[0] is None

def test_load_correction():
    assert load_corrected(5, 50) == 20 and load_corrected(5, 10) == 20  # capped at 4x
    assert load_corrected(5, 100) == 5

def test_group_relative():
    r = [{"asset": a, "group": "g", "temp_c": t, "load_pct": 100} for a, t in [("a", 30), ("b", 30.5), ("c", 50)]]
    o = triage(r)
    assert len(o) == 1 and o[0]["asset"] == "c" and o[0]["priority"] == 1

def test_low_load_escalates():
    r = [{"asset": a, "group": "g", "temp_c": t, "load_pct": 50} for a, t in [("a", 30), ("b", 30), ("c", 35)]]
    assert triage(r)[0]["priority"] == 1  # 5C at 50% load ~ 20C at full load
