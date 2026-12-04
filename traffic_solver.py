import sympy as sp


def solve_traffic(junctions, known):
    """
    junctions: {"J1": {"in": [...], "out": [...]}, ...}
    known:     {"R1": 300, ...}  road -> measured vehicles per hour
    """
    roads = sorted({r for j in junctions.values() for r in j["in"] + j["out"]})
    unknown = [r for r in roads if r not in known]
    sym = {r: sp.Symbol(r) for r in unknown}
    flow = {r: (sp.Integer(known[r]) if r in known else sym[r]) for r in roads}

    # Step 1: each junction gives (in - out) = 0
    eqs = [sp.sympify(sum(flow[r] for r in j["in"]) - sum(flow[r] for r in j["out"]))
           for j in junctions.values()]

    # All flows known: just check the equations directly
    if not unknown:
        ok = all(sp.simplify(e) == 0 for e in eqs)
        return {"status": "UNIQUE" if ok else "NO SOLUTION",
                "flows": {}, "verified": ok, "negative": [], "feasible_range": None}

    # Step 2: matrix form and rank test
    syms = [sym[r] for r in unknown]
    n = len(unknown)
    A, b = sp.linear_eq_to_matrix(eqs, syms)
    rank_A = A.rank()
    rank_Ab = A.row_join(b).rank()

    if rank_A < rank_Ab:
        return {"status": "NO SOLUTION",
                "flows": {}, "verified": False, "negative": [], "feasible_range": None}

    status = "UNIQUE" if rank_A == n else f"MANY ({n - rank_A} free variable(s))"
    sol = list(sp.linsolve((A, b), syms))[0]
    flows = dict(zip(unknown, sol))

    # Step 3: verify by substituting back into the original equations
    verified = all(sp.simplify(e.subs(flows)) == 0 for e in eqs)

    # Step 4: physical check (no negative flows)
    negative = [r for r, v in flows.items() if v.is_number and v < 0]
    free = sorted({s for v in sol for s in sp.sympify(v).free_symbols}, key=str)
    feasible_range = None
    if len(free) == 1:
        t = free[0]
        region = sp.Interval(-sp.oo, sp.oo)
        for v in sol:
            if v.free_symbols:
                region = region.intersect(sp.solveset(sp.Ge(v, 0), t, domain=sp.S.Reals))
            elif v < 0:
                region = sp.EmptySet
        feasible_range = region

    return {"status": status, "flows": flows, "verified": verified,
            "negative": negative, "feasible_range": feasible_range}


def report(name, result):
    print(f"\n=== {name} ===")
    print("Result:", result["status"])
    if result["status"] == "NO SOLUTION":
        print("The measured counts contradict the junction rules. Recheck the counters.")
        return
    for r, v in result["flows"].items():
        print(f"  {r} = {v}")
    print("Substitution check:", "PASS" if result["verified"] else "FAIL")
    if result["negative"]:
        print("Physically impossible, negative flow on:", result["negative"])
    if result["feasible_range"] is not None:
        print("Feasible range for the free variable:", result["feasible_range"])


if __name__ == "__main__":
    # Four junctions. R1 enters the city, R7 leaves it.
    junctions = {
        "J1": {"in": ["R1"], "out": ["R2", "R3"]},
        "J2": {"in": ["R2"], "out": ["R4", "R5"]},
        "J3": {"in": ["R3", "R4"], "out": ["R6"]},
        "J4": {"in": ["R5", "R6"], "out": ["R7"]},
    }
    cases = {
        "A: expect one answer":   {"R1": 300, "R3": 100, "R4": 80, "R7": 300},
        "B: expect no answer":    {"R1": 300, "R4": 80, "R7": 350},
        "C: expect many answers": {"R1": 300, "R4": 80, "R7": 300},
    }
    for name, known in cases.items():
        report(name, solve_traffic(junctions, known))
