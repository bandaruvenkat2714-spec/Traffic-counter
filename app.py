import streamlit as st
from traffic_solver import solve_traffic

st.title("City Traffic Flow Solver")

st.markdown("**Junctions**: one per line, in the form `J1: R1 | R2,R3` (incoming | outgoing).")
junction_text = st.text_area(
    "Junctions",
    "J1: R1 | R2,R3\nJ2: R2 | R4,R5\nJ3: R3,R4 | R6\nJ4: R5,R6 | R7",
    height=120,
)

st.markdown("**Known counts**: one per line, in the form `R1=300`.")
known_text = st.text_area("Known counts", "R1=300\nR4=80\nR7=300", height=100)


def parse_junctions(text):
    junctions = {}
    for line in text.strip().splitlines():
        name, rest = line.split(":", 1)
        ins, outs = rest.split("|")
        junctions[name.strip()] = {
            "in": [r.strip() for r in ins.split(",") if r.strip()],
            "out": [r.strip() for r in outs.split(",") if r.strip()],
        }
    return junctions


def parse_known(text):
    known = {}
    for line in text.strip().splitlines():
        road, value = line.split("=")
        known[road.strip()] = float(value)
    return known


if st.button("Solve"):
    try:
        junctions = parse_junctions(junction_text)
        known = parse_known(known_text)
        result = solve_traffic(junctions, known)
    except ValueError:
        st.error("Could not read the input. Check the format of each line.")
        st.stop()

    status = result["status"]
    if status == "NO SOLUTION":
        st.error("NO SOLUTION: the counts contradict the junction rules. Recheck the counters.")
    elif status == "UNIQUE":
        st.success("UNIQUE: exactly one set of flows fits.")
    else:
        st.warning(f"{status}: several sets of flows fit.")

    if result["flows"]:
        st.subheader("Road flows")
        st.table({"Road": list(result["flows"].keys()),
                  "Flow": [str(v) for v in result["flows"].values()]})

    if status != "NO SOLUTION":
        st.write("Substitution check:", "PASS" if result["verified"] else "FAIL")
    if result["negative"]:
        st.error(f"Physically impossible, negative flow on: {result['negative']}")
    if result["feasible_range"] is not None:
        st.info(f"Feasible range for the free variable: {result['feasible_range']}")
