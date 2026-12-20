"""Build the Folium launch-record and proximity map used in the capstone."""
from math import atan2, cos, radians, sin, sqrt
from pathlib import Path

import folium
import pandas as pd
from folium.features import DivIcon
from folium.plugins import MarkerCluster, MousePosition

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "spacex_launch_geo.csv"
df = pd.read_csv(DATA)


def haversine_km(a, b):
    """Great-circle distance for (latitude, longitude) pairs."""
    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6373.0 * 2 * atan2(sqrt(h), sqrt(1 - h))


# These are the selected points and distance method documented in the IBM
# Folium lab. They are map-sampled examples, not a live GIS nearest-feature scan.
poi_points = {
    "CCAFS LC-40": {
        "coastline": (28.56340, -80.56796), "railway": (28.57217, -80.58528),
        "highway": (28.56301, -80.57076), "city": (28.10469, -80.64784),
    },
    "CCAFS SLC-40": {
        "coastline": (28.56409, -80.56806), "railway": (28.57217, -80.58528),
        "highway": (28.56385, -80.57088), "city": (28.10469, -80.64784),
    },
    "KSC LC-39A": {
        "coastline": (28.60283, -80.58815), "railway": (28.57314, -80.65398),
        "highway": (28.57307, -80.65553), "city": (28.10469, -80.64784),
    },
    "VAFB SLC-4E": {
        "coastline": (34.63470, -120.62531), "railway": (34.63585, -120.62401),
        "highway": (34.70480, -120.56940), "city": (34.64253, -120.47331),
    },
}

site_rows = df.groupby("Launch Site", as_index=False).first()
site_coords = {
    r["Launch Site"]: (float(r["Lat"]), float(r["Long"]))
    for _, r in site_rows.iterrows()
}
m = folium.Map(location=[32, -100], zoom_start=4, tiles="OpenStreetMap", control_scale=True)
sites_layer = folium.FeatureGroup(name="Launch pads", show=True).add_to(m)
for _, row in site_rows.iterrows():
    site = row["Launch Site"]
    n = int((df["Launch Site"] == site).sum())
    successes = int(df.loc[df["Launch Site"] == site, "class"].sum())
    folium.CircleMarker(
        [row["Lat"], row["Long"]], radius=8, color="#173f5f", weight=2,
        fill=True, fill_color="#f6c85f", fill_opacity=1,
        tooltip=site,
        popup=f"<b>{site}</b><br>Launch records: {n}<br>Successful landings: {successes}/{n}",
    ).add_to(sites_layer)

records_layer = folium.FeatureGroup(name="Launch records: green success / red failure", show=True).add_to(m)
cluster = MarkerCluster(name="Launch record clusters", show=True).add_to(records_layer)
for _, row in df.iterrows():
    success = int(row["class"]) == 1
    outcome = "Successful landing" if success else "Unsuccessful landing"
    payload = "Unknown" if pd.isna(row["Payload Mass (kg)"]) else f"{row['Payload Mass (kg)']:,.0f} kg"
    popup = (
        f"<b>Flight {int(row['Flight Number'])}</b><br>{row['Date']}<br>"
        f"{row['Launch Site']}<br>{outcome}<br>Orbit: {row['Orbit']}<br>"
        f"Payload: {payload}"
    )
    folium.CircleMarker(
        [row["Lat"], row["Long"]], radius=6,
        color="#16803c" if success else "#cb3d3d",
        fill=True, fill_color="#16803c" if success else "#cb3d3d",
        fill_opacity=0.88, weight=1, popup=popup,
    ).add_to(cluster)

poi_colors = {"coastline": "#1596a5", "railway": "#8e5ea2", "highway": "#dd8a00", "city": "#536878"}
for kind, color in poi_colors.items():
    layer = folium.FeatureGroup(name=f"Selected {kind} points and distances", show=False).add_to(m)
    for site, points in poi_points.items():
        start = site_coords[site]
        end = points[kind]
        distance = haversine_km(start, end)
        folium.PolyLine(
            [start, end], color=color, weight=2, opacity=0.8,
            tooltip=f"{site} to selected {kind}: {distance:.2f} km",
        ).add_to(layer)
        folium.CircleMarker(
            end, radius=4, color=color, fill=True, fill_color=color, fill_opacity=0.95,
            tooltip=f"{site} {kind}: {distance:.2f} km",
        ).add_to(layer)
        folium.Marker(
            end,
            icon=DivIcon(icon_size=(110, 18), icon_anchor=(0, 0),
                        html=f'<div style="font-size:10px;color:{color};font-weight:bold">{distance:.2f} km</div>'),
        ).add_to(layer)

MousePosition(position="topright", separator=" | ", prefix="Lat / Long:").add_to(m)
folium.LayerControl(collapsed=False).add_to(m)
m.save(ROOT / "assets" / "launch_site_map.html")
print(ROOT / "assets" / "launch_site_map.html")
