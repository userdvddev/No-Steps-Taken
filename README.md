# No Steps Taken
**A Wheelchair-First Campus Route Finder**

An interactive application built with Python and Streamlit that models the University of the Philippines Cebu campus as an undirected, weighted, attributed graph. Designed for wheelchair users in mind, it calculates the fastest **step-free** route between buildings while allowing users to avoid steep ramps and survey path terrain.

---

## Project Structure

```text
.
├── campus_data.json   # Campus map data (buildings, walkways, times, accessibility attributes)
├── graph.py           # Custom adjacency list implementation & constrained Dijkstra's algorithm
├── app.py             # Streamlit route finder and interactive campus map
├── map.py              # Campus map layout, SVG generation, and asset loading
├── assets/
│   ├── app.css        # Application styles
│   ├── map.css        # Interactive map styles
│   └── map.html       # Interactive map template
├── requirements.txt   # Python dependencies
└── README.md          # Setup and run instructions
```

Walkway times in `campus_data.json` are rough 1–3 minute estimates per connection,
not measured wheelchair travel times. Validate these estimates on campus before
relying on them for trip planning.

The map displays the campus network and highlights the selected route.