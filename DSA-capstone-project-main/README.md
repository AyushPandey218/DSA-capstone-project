# Smart Delivery Route Optimization System

## Overview
A Python/Streamlit mini-project that models delivery locations as a weighted graph,
uses Dijkstra's algorithm for shortest paths, applies a greedy nearest-neighbour
heuristic for delivery sequencing, and visualizes routes and performance metrics.

## Quick start on this computer
Double-click `START.bat`. It uses the prepared environment and opens the dashboard.
Keep the terminal open while using the app; press Ctrl+C to stop it.

## Completed improvements
- Delivery sequence matches the calculated greedy schedule.
- Equal-distance choices use alphabetical tie-breaking for repeatable results.
- Optional return-to-depot leg is included in distance, time, and reference comparison.
- Download the leg-by-leg route as CSV.
- Routing logic is separated in `routing.py` for testing and explanation.

The default selection A, C, E, G gives 21 km, or 33 km with a return to depot.
At 30 km/h and 5 minutes per delivery, these take 62 and 86 minutes respectively.
Passing through a delivery location is treated as transit until its scheduled leg.

## Requirements
- Python 3.12+ (tested with 3.12)
- Streamlit
- NetworkX
- Matplotlib
- Pandas

## Setup
```bash
python -m venv .venv
```
Windows:
```bash
.venv\Scripts\activate
```
Install dependencies:
```bash
pip install -r requirements.txt
```
Run:
```bash
streamlit run app.py
```
Open the local URL shown in the terminal (normally http://localhost:8501).

For the exact tested versions, install `requirements-lock.txt` instead.
Run the checks with `python -m unittest -v`. Routing checks cover every subset of
the seven stops with and without a return trip (256 cases). The dashboard test
covers default results, the return-trip control, and an empty selection.

## Algorithms
1. Weighted undirected graph: locations are nodes and roads are edges weighted by kilometres.
2. Dijkstra: calculates the shortest road path and distance between two nodes.
3. Greedy nearest neighbour: repeatedly selects the unvisited delivery location with
   the smallest shortest-path distance from the current location.
4. Metrics: optimized distance, estimated driving/service time, and comparison against
   a simple alphabetical reference order.

## Limitations
The data is simulated. The application does not use live maps, traffic, vehicle capacity,
time windows, or multiple vehicles. Greedy nearest-neighbour is a heuristic and is not
guaranteed to find the globally optimal travelling-salesperson route.
