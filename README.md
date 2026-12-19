# Path of Least Resistance
**A Campus Accessible & Rain-Safe Route Finder**

An interactive web application built with Python and Streamlit that models a university campus as an undirected, weighted, attributed graph. It helps students, staff, and visitors find the fastest walking route between buildings while dynamically filtering out stairs or uncovered walkways.

---

## Project Structure

```text
.
├── campus_data.json   # Campus map data (buildings, walkways, times, accessibility/cover tags)
├── graph.py           # Custom adjacency list implementation & Dijkstra's algorithm
├── app.py             # Streamlit web interface
├── requirements.txt   # Python dependencies
└── README.md          # Setup and run instructions