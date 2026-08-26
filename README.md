# ISS Live Tracker System

A real-time International Space Station (ISS) tracking application that fetches orbital coordinates, logs data to daily CSV files using Indian Standard Time (IST), and generates an interactive, auto-refreshing map.

## Prerequisites & Installation

This project requires Python 3 and a virtual environment (`venv`). Follow these steps to configure your environment and install the necessary dependencies:

### 1. Set Up a Virtual Environment
Create and activate a virtual environment to isolate the project dependencies:

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
Install the required third-party libraries using `pip`:
```bash
pip install requests folium
```

## Dependencies Listed
* **`requests`**: Handles HTTP requests to fetch real-time telemetry from the Open Notify API.
* **`folium`**: Generates interactive Leaflet maps and injects auto-refresh metadata.
* **`os`**, **`webbrowser`**, **`time`**, **`csv`**, **`datetime`**: Standard Python built-in libraries (no additional installation needed).

## Operational Workflow

Once configured, execute the tracking script:
```bash
python iss_tracker.py
```

The application performs the following automated activities:
1. **Initialisation**: Launches the core tracking loop and pre-creates a placeholder map file.
2. **Live Browser Sync**: Automatically opens your default web browser to display the interactive `iss_live_tracker.html` file.
3. **Telemetry Fetching**: Queries the Open Notify API every 20 seconds for the exact latitude and longitude of the ISS.
4. **Daily Data Logging**: Formats the current time to Indian Standard Time (IST) and appends data to a dynamically named file (`iss_telemetry_YYYYMMDD.csv`).
5. **Mapping & Path Plotting**: Dynamically centers the map on the station's active coordinates, marks its current position with a red rocket icon, and renders a persistent red tracking vector (`PolyLine`) showing historical orbital movements.
6. **Auto-Refresh Injection**: Embeds a HTML meta-refresh macro tag into the generated file so the open browser tab reloads automatically every 20 seconds.
7. **Clean Shutdown**: Listens for a terminal interrupt (`Ctrl+C`) to cleanly terminate the loop without corrupting active CSV file logs.
