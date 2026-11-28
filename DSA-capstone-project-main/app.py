import os
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).parent / ".matplotlib"))

import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Delivery Route Planner", layout="wide")

from routing import build_graph, optimize_route, route_distance

def draw_network(graph, route, delivery_stops):
    pos = nx.get_node_attributes(graph, "pos")
    fig, ax = plt.subplots(figsize=(10, 5.7))
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#ffffff')
    nx.draw_networkx_edges(graph, pos, ax=ax, edge_color="#dce5e9", width=2)
    nx.draw_networkx_nodes(graph, pos, nodelist=list(graph.nodes),
                           node_color="#edf2f5", node_size=850,
                           edgecolors="#c4d3db", linewidths=1.5, ax=ax)
    nx.draw_networkx_nodes(graph, pos, nodelist=["Depot"], node_color="#34495e",
                           node_shape='s', node_size=1300, ax=ax)
    if delivery_stops:
        nx.draw_networkx_nodes(graph, pos, nodelist=delivery_stops,
                               node_color="#c7def4", node_size=1000, ax=ax)
    nx.draw_networkx_labels(graph, pos, labels={n:n for n in graph if n != 'Depot'},
                            font_color='#34495e', font_size=10, font_weight="bold", ax=ax)
    nx.draw_networkx_labels(graph, pos, labels={'Depot':'DEPOT'}, font_color='white',
                            font_size=8, font_weight='bold', ax=ax)
    edge_labels = nx.get_edge_attributes(graph, "weight")
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels,
                                 font_size=8, font_color='#738792',
                                 bbox=dict(facecolor='white', edgecolor='none', pad=2), ax=ax)
    # Draw each optimized shortest-path leg in route order.
    for u, v in zip(route, route[1:]):
        if graph.has_edge(u, v):
            nx.draw_networkx_edges(graph, pos, edgelist=[(u, v)],
                                   edge_color="#4477aa", width=3.5, ax=ax,
                                   arrows=True, arrowstyle='-|>', arrowsize=15,
                                   node_size=1100, connectionstyle='arc3,rad=0.04')
    ax.margins(.15)
    ax.axis("off")
    fig.tight_layout()
    return fig

st.title("Delivery Route Planner")
st.caption("Select delivery locations to calculate a route and estimate travel time.")

G = build_graph()
all_locations = [n for n in G.nodes if n != "Depot"]

with st.sidebar:
    st.header("Route settings")
    selected = st.multiselect(
        "Select delivery locations",
        all_locations,
        default=["A", "C", "E", "G"]
    )
    return_to_depot = st.checkbox("Return to depot", value=False)
    speed = st.number_input("Average vehicle speed (km/hour)", min_value=5,
                            max_value=100, value=30, step=5)
    service_time = st.number_input("Service time per delivery (minutes)",
                                   min_value=0, max_value=60, value=5, step=1)
    st.divider()
    st.caption("SAMPLE NETWORK · 8 LOCATIONS")
    st.caption("Adjust the stops and vehicle settings to update your plan instantly.")

if not selected:
    st.warning("Select at least one delivery location to calculate a route.")
    st.stop()

route, total_km, legs = optimize_route(G, "Depot", selected, return_to_depot)
travel_minutes = (total_km / speed) * 60
service_minutes = len(selected) * service_time
total_minutes = travel_minutes + service_minutes

# A simple reference route uses the selected locations in alphabetical order.
reference_order = ["Depot"] + sorted(selected) + (["Depot"] if return_to_depot else [])
reference_km = route_distance(G, reference_order)
saving = reference_km - total_km
saving_pct = (saving / reference_km * 100) if reference_km else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Optimized distance", f"{total_km:.1f} km")
c2.metric("Estimated total time", f"{total_minutes:.0f} min")
c3.metric("Delivery stops", str(len(selected)))
c4.metric("Distance saved vs. reference", f"{saving:.1f} km", f"{saving_pct:.1f}%")

st.divider()
left, right = st.columns([1.7, 1], gap="large")
with left:
    st.subheader("Route map")
    st.caption("Square: depot · Blue circles: delivery stops · Lines: roads (km)")
    fig = draw_network(G, route, selected)
    st.pyplot(fig, width="stretch")
    plt.close(fig)
with right:
    st.subheader("Delivery order")
    sequence = ["Depot"] + [leg["To"] for leg in legs]
    st.write(" → ".join(sequence))
    st.caption("Each leg follows the shortest road path. Passing through a stop does not count as a scheduled delivery.")
    st.dataframe(pd.DataFrame(legs), width="stretch", hide_index=True)

st.download_button("Download route CSV", pd.DataFrame(legs).to_csv(index=False).encode("utf-8-sig"),
                   file_name="delivery_route.csv", mime="text/csv")

st.divider()
st.subheader("Route comparison")
p1, p2 = st.columns(2)
with p1:
    st.write("**Distance comparison**")
    comparison = pd.DataFrame({
        "Route": ["Alphabetical reference", "Greedy optimized"],
        "Distance (km)": [reference_km, total_km]
    }).set_index("Route")
    st.bar_chart(comparison, color="#4477aa", height=240)
with p2:
    st.write("**Estimated time breakdown**")
    timing = pd.DataFrame({
        "Activity": ["Driving", "Delivery service"],
        "Minutes": [travel_minutes, service_minutes]
    }).set_index("Activity")
    st.bar_chart(timing, color="#52798c", height=240)

st.subheader("How it works")
st.markdown("""
- **Graph model:** Each location is a vertex; each road is an undirected weighted edge.
- **Shortest path:** Dijkstra's algorithm finds the minimum-distance road path between two locations.
- **Scheduling:** Greedy nearest-neighbour chooses the unvisited delivery stop with the smallest shortest-path distance from the current location.
- **Time estimate:** Driving time is total distance divided by average speed; service time is added for every delivery.
""")
st.caption("This is a simulation using sample road distances, not live traffic or GPS data. The greedy method is a heuristic and does not guarantee the globally shortest multi-stop tour.")

