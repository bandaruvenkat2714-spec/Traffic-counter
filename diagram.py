import networkx as nx
import matplotlib.pyplot as plt
import sympy as sp
from traffic_solver import solve_traffic


def r_src(junctions, road):
    for name, j in junctions.items():
        if road in j["out"]:
            return name
    return "IN"


def r_dst(junctions, road):
    for name, j in junctions.items():
        if road in j["in"]:
            return name
    return "OUT"


def draw_network(junctions, known, save_path=None):
    result = solve_traffic(junctions, known)

    G = nx.DiGraph()
    for jname, j in junctions.items():
        for r in j["in"]:
            G.add_edge(r_src(junctions, r), jname, road=r)
        for r in j["out"]:
            G.add_edge(jname, r_dst(junctions, r), road=r)

    colors, labels = [], {}
    for u, v, data in G.edges(data=True):
        r = data["road"]
        if r in known:
            colors.append("tab:blue")
            labels[(u, v)] = f"{r}={known[r]}"
        elif r in result["flows"] and sp.sympify(result["flows"][r]).is_number:
            colors.append("tab:green")
            labels[(u, v)] = f"{r}={result['flows'][r]}"
        else:
            colors.append("tab:orange")
            labels[(u, v)] = f"{r}={result['flows'].get(r, '?')}"

    pos = nx.spring_layout(G, seed=3)
    nx.draw(G, pos, with_labels=True, node_color="lightgray", node_size=1200,
            edge_color=colors, width=2.5, arrows=True, arrowsize=20)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, font_size=9)
    plt.title(f"Status: {result['status']}")
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    junctions = {
        "J1": {"in": ["R1"], "out": ["R2", "R3"]},
        "J2": {"in": ["R2"], "out": ["R4", "R5"]},
        "J3": {"in": ["R3", "R4"], "out": ["R6"]},
        "J4": {"in": ["R5", "R6"], "out": ["R7"]},
    }
    draw_network(junctions, {"R1": 300, "R4": 80, "R7": 300}, save_path="network.png")
