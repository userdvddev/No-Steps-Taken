# No Steps Taken
**A Wheelchair-First Campus Route Finder**

An interactive application built with Python and Streamlit that models the University of the Philippines Cebu campus as an undirected, weighted, attributed graph. Designed for wheelchair users in mind, it calculates the fastest **step-free** route between buildings while allowing users to avoid steep ramps and survey path terrain.

---

## Project Structure

```text
.
├── campus_data.json   # Campus map data
├── graph.py           # Custom adjacency list implementation & constrained Dijkstra's algorithm
├── app.py             # App setup, route calculation, and session state
├── ui.py              # Streamlit form and route-result rendering
├── map.py             # Campus map layout, SVG generation, and asset loading
├── assets/
│   ├── app.css        # Application styles
│   ├── map.css        # Interactive map styles
│   ├── map.html       # Interactive map template
│   └── templates/     # Route summary, stop card, and overview HTML
├── requirements.txt   # Python dependencies
└── README.md          # Setup and run instructions
```

Walkway distances in `campus_data.json` are estimates, and travel times are calculated
using a rough 0.8 m/s wheelchair speed. Actual speeds and conditions vary. 

The map displays the campus network and highlights the selected route.

---

## Requirements

- Python 3.9 or newer
- A terminal or command prompt

## Setup and run

From the project directory, create and activate a virtual environment.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`. Open that
URL in a browser. If port 8501 is already in use, Streamlit will automatically
choose another available port.

To stop the application, press `Ctrl+C` in the terminal.