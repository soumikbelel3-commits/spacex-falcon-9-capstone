"""Create static evidence charts for the Folium slides."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
df = pd.read_csv(ROOT / "data" / "spacex_launch_geo.csv")
sites = df.groupby("Launch Site", as_index=False).first()
counts = df.groupby("Launch Site").agg(records=("class", "size"), successes=("class", "sum"))

# Static slide view: tiny coordinate offsets make coincident launches visible.
# The interactive map keeps exact launch-pad coordinates and clusters records.
rng = np.random.default_rng(17)
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), facecolor="#f3f7fa", gridspec_kw={"width_ratios": [1.6, 1]})
for ax in axes:
    ax.set_facecolor("#f3f7fa")
regions = [(axes[0], ["CCAFS LC-40", "CCAFS SLC-40", "KSC LC-39A"], (-80.68,-80.54), (28.54,28.60), "Cape Canaveral"),
           (axes[1], ["VAFB SLC-4E"], (-120.65,-120.55), (34.61,34.72), "Vandenberg")]
for ax, region_sites, xlim, ylim, region_title in regions:
    for i, site_name in enumerate(region_sites):
        site = sites.loc[sites["Launch Site"] == site_name].iloc[0]
        group = df[df["Launch Site"] == site_name]
        lat = group["Lat"].to_numpy() + rng.normal(0, 0.0045, len(group))
        lon = group["Long"].to_numpy() + rng.normal(0, 0.0045, len(group))
        success = group["class"].to_numpy() == 1
        ax.scatter(lon[success], lat[success], s=42, c="#16803c", edgecolor="white", linewidth=0.6, zorder=3)
        ax.scatter(lon[~success], lat[~success], s=42, c="#cb3d3d", edgecolor="white", linewidth=0.6, zorder=3)
        ax.scatter(site["Long"], site["Lat"], s=150, marker="*", c="#f0a35e", edgecolor="#12263a", linewidth=1, zorder=4)
        n = int(counts.loc[site_name, "records"]); ok = int(counts.loc[site_name, "successes"])
        offsets = [(6, 10), (6, -21), (-85, 19)]
        ax.annotate(f"{site_name}\n{ok}/{n} landed", (site["Long"], site["Lat"]), xytext=offsets[i],
                    textcoords="offset points", fontsize=8, color="#12263a", weight="bold")
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.set_xlabel("Longitude", color="#12263a"); ax.set_ylabel("Latitude", color="#12263a")
    ax.set_title(region_title, fontsize=12, weight="bold", color="#12263a")
    ax.grid(color="#d9e3ea", linewidth=0.7)
    ax.tick_params(labelsize=8)
axes[0].scatter([], [], s=42, c="#16803c", label="Successful landing")
axes[0].scatter([], [], s=42, c="#cb3d3d", label="Unsuccessful landing")
axes[0].scatter([], [], s=100, marker="*", c="#f0a35e", edgecolor="#12263a", label="Launch pad")
axes[0].legend(frameon=False, loc="lower left", ncol=3, fontsize=8)
fig.suptitle("56 launch records by pad and landing outcome", x=0.05, ha="left", fontsize=15, weight="bold", color="#12263a")
fig.text(0.01, 0.015, "Small coordinate jitter separates coincident records. The interactive map uses exact coordinates and clusters records.",
         fontsize=8, color="#667787")
fig.tight_layout(rect=(0, 0.045, 1, 0.94))
fig.savefig(ROOT / "assets" / "launch_record_markers.png", dpi=180, facecolor=fig.get_facecolor())
plt.close(fig)

# Per-site distances from the selected course-lab point coordinates.
poi_points = {
    "CCAFS LC-40": [(28.56340,-80.56796),(28.57217,-80.58528),(28.56301,-80.57076),(28.10469,-80.64784)],
    "CCAFS SLC-40": [(28.56409,-80.56806),(28.57217,-80.58528),(28.56385,-80.57088),(28.10469,-80.64784)],
    "KSC LC-39A": [(28.60283,-80.58815),(28.57314,-80.65398),(28.57307,-80.65553),(28.10469,-80.64784)],
    "VAFB SLC-4E": [(34.63470,-120.62531),(34.63585,-120.62401),(34.70480,-120.56940),(34.64253,-120.47331)],
}
def haversine(a, b):
    from math import atan2, cos, radians, sin, sqrt
    lat1, lon1 = map(radians, a); lat2, lon2 = map(radians, b)
    dlat, dlon = lat2-lat1, lon2-lon1
    h = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return 6373.0*2*atan2(sqrt(h),sqrt(1-h))

categories = ["Coastline", "Railway", "Highway", "Selected city"]
fig, ax = plt.subplots(figsize=(11, 2.6), facecolor="#f3f7fa")
ax.set_facecolor("#f3f7fa")
y = np.arange(len(poi_points))
colors = ["#1596a5", "#8e5ea2", "#dd8a00", "#536878"]
width = 0.18
for j, (cat, color) in enumerate(zip(categories, colors)):
    values=[]
    for site, points in poi_points.items():
        sr = sites.loc[sites["Launch Site"] == site].iloc[0]
        values.append(haversine((sr["Lat"],sr["Long"]), points[j]))
    bars = ax.barh(y + (j-1.5)*width, values, height=width*0.9, color=color, label=cat)
    for bar, value in zip(bars, values):
        ax.text(bar.get_width()+0.45, bar.get_y()+bar.get_height()/2, f"{value:.2f}", va="center", fontsize=8, color="#12263a")
ax.set_yticks(y, list(poi_points.keys()))
ax.invert_yaxis()
ax.set_xlim(0, 62)
ax.set_xlabel("Approximate straight-line distance (km)")
ax.set_title("Distance from launch pad to selected map points", loc="left", fontsize=14, weight="bold", color="#12263a", pad=12)
ax.grid(axis="x", color="#d9e3ea", linewidth=0.7)
ax.set_axisbelow(True)
ax.legend(frameon=False, ncol=4, loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(ROOT / "assets" / "launch_proximity_distances.png", dpi=180, facecolor=fig.get_facecolor())
plt.close(fig)
