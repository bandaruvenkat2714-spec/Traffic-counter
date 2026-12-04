from traffic_solver import solve_traffic

JUNCTIONS = {
    "J1": {"in": ["R1"], "out": ["R2", "R3"]},
    "J2": {"in": ["R2"], "out": ["R4", "R5"]},
    "J3": {"in": ["R3", "R4"], "out": ["R6"]},
    "J4": {"in": ["R5", "R6"], "out": ["R7"]},
}


def test_case_a_unique():
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R3": 100, "R4": 80, "R7": 300})
    assert r["status"] == "UNIQUE"
    assert r["verified"]
    assert int(r["flows"]["R2"]) == 200
    assert int(r["flows"]["R5"]) == 120
    assert int(r["flows"]["R6"]) == 180


def test_case_b_no_solution():
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R4": 80, "R7": 350})
    assert r["status"] == "NO SOLUTION"


def test_case_c_many_solutions():
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R4": 80, "R7": 300})
    assert r["status"].startswith("MANY")
    assert r["verified"]
    assert r["feasible_range"] is not None


def test_all_roads_known_consistent():
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R2": 200, "R3": 100, "R4": 80,
                                  "R5": 120, "R6": 180, "R7": 300})
    assert r["status"] == "UNIQUE"


def test_all_roads_known_inconsistent():
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R2": 200, "R3": 100, "R4": 80,
                                  "R5": 120, "R6": 180, "R7": 999})
    assert r["status"] == "NO SOLUTION"


def test_negative_flow_detected():
    # R3 = 400 forces R2 = -100, which is impossible
    r = solve_traffic(JUNCTIONS, {"R1": 300, "R3": 400, "R4": 0, "R7": 300})
    assert "R2" in r["negative"]


def test_three_junction_network():
    # One entry road R1 splits into R2 and R3, which merge into R4 and leave.
    junctions = {
        "A": {"in": ["R1"], "out": ["R2", "R3"]},
        "B": {"in": ["R2", "R3"], "out": ["R4"]},
    }
    r = solve_traffic(junctions, {"R1": 500, "R2": 200, "R4": 500})
    assert r["status"] == "UNIQUE"
    assert int(r["flows"]["R3"]) == 300
