import os
import webbrowser
import time
from datetime import datetime, timedelta, timezone
import csv
import requests
import folium

def get_iss_position():
    """Fetches real-time coordinates from the Open Notify API."""
    api_url = "http://api.open-notify.org/iss-now.json"
    try:
        response = requests.get(api_url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # FIXED: Open Notify nests lat/lon inside the 'iss_position' object as strings
        position = data.get("iss_position", {})
        lat = float(position.get("latitude", 0.0))
        lon = float(position.get("longitude", 0.0))
        return lat, lon
    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error fetching telemetry data: {e}")
        return None

def log_to_csv(lat, lon):
    """Logs telemetry data to a dynamically named CSV based on the current IST date."""
    utc_now = datetime.now(timezone.utc)
    ist_offset = timezone(timedelta(hours=5, minutes=30))
    ist_now = utc_now.astimezone(ist_offset)
    
    timestamp_ist = ist_now.strftime("%Y-%m-%d %H:%M:%S")
    date_suffix = ist_now.strftime("%Y%m%d")  # Generates YYYYMMDD string
    
    filename = f"iss_telemetry_{date_suffix}.csv"
    file_exists = os.path.isfile(filename)
    
    with open(filename, mode='a', newline='', encoding='utf-8') as csv_file:
        writer = csv.writer(csv_file)
        
        if not file_exists:
            writer.writerow(["Timestamp (IST)", "Latitude", "Longitude"])
            
        writer.writerow([timestamp_ist, lat, lon])
        
    return timestamp_ist, filename

def start_live_tracker(interval_seconds=10):
    """Executes the tracking loop, updates map paths, logs data daily, and modifies HTML."""
    map_filename = "iss_live_tracker.html"
    file_path = os.path.abspath(map_filename)
    coordinate_history = []
    
    print("🛰️ Launching ISS Live Tracker System...")
    print(f"🔄 Browser view will auto-refresh every {interval_seconds} seconds.")
    print("🛑 Press Ctrl+C in your terminal console to shut down.")
    
    # Open the browser view immediately at script launch so users can watch updates live
    if not os.path.exists(map_filename):
        # Create a placeholder file so the browser doesn't throw a 'File Not Found' error
        initial_map = folium.Map(location=[0, 0], zoom_start=2)
        initial_map.save(map_filename)
    webbrowser.open(f"file://{file_path}")
     
    try:
        while True:
            coords = get_iss_position()
            if coords:
                lat, lon = coords
                coordinate_history.append((lat, lon))
                
                timestamp_str, current_log_name = log_to_csv(lat, lon)
                print(f"[{timestamp_str}] Lat {lat:>7.4f} | Lon {lon:>7.4f} -> Saved to {current_log_name}")
                
                # Base map generation centered on the active target location
                iss_map = folium.Map(location=[lat, lon], zoom_start=4)

                # Draw the historical orbital pathway
                if len(coordinate_history) > 1:
                    folium.PolyLine(
                        locations=coordinate_history,
                        color="#d9534f",
                        weight=3.5,
                        opacity=0.8,
                        tooltip="Tracked Vector History"
                    ).add_to(iss_map)
                
                # Configure custom active tracker pinpoint marker
                folium.Marker(
                    location=[lat, lon],
                    popup=f"<b>ISS Live Location</b><br>IST: {timestamp_str}<br>Lat: {lat:.4f}<br>Lon: {lon:.4f}",
                    icon=folium.Icon(color="red", icon="rocket", prefix="fa")
                ).add_to(iss_map)
                
                # AUTO-RELOAD INJECTED MACRO
                refresh_macro = folium.Element(f'<meta http-equiv="refresh" content="{interval_seconds}">')
                iss_map.get_root().header.add_child(refresh_macro)
                
                # Commit updates to file system disk storage
                iss_map.save(map_filename)
                
            time.sleep(interval_seconds)
            
    except KeyboardInterrupt:
        print("\nTelemetry connection closed cleanly. Daily log saved successfully!")

if __name__ == "__main__":
    # Lowered interval to 20s since Open Notify doesn't enforce strict rate limiting
    start_live_tracker(interval_seconds=20)
