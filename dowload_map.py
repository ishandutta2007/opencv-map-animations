import os
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import box

# Place these 3 ZIP files in the same folder as this script (downloaded via your browser)
FILES = {
    "countries": "ne_10m_admin_0_countries.zip",
    "rivers": "ne_10m_rivers_lake_centerlines.zip",
    "lakes": "ne_10m_lakes.zip",
}

missing = [f for f in FILES.values() if not os.path.exists(f)]
if missing:
    raise FileNotFoundError(
        f"Missing files in {os.getcwd()}: {missing}\n"
        "Download them in your browser from:\n"
        "1. https://naturalearthdata.com (Admin 0 - Countries)\n"
        "2. https://naturalearthdata.com (Rivers + lake centerlines & Lakes)"
    )

# 1. Load directly from the local ZIP archives (no unzipping required)
print("Reading local ZIP archives...")
world = gpd.read_file(FILES["countries"])
rivers = gpd.read_file(FILES["rivers"])
lakes = gpd.read_file(FILES["lakes"])

# 2. Define India bounding box (lon_min, lat_min, lon_max, lat_max)
MIN_LON, MIN_LAT, MAX_LON, MAX_LAT = 67.5, 6.0, 98.0, 37.5
bbox = gpd.GeoDataFrame(geometry=[box(MIN_LON, MIN_LAT, MAX_LON, MAX_LAT)], crs="EPSG:4326")

print("Clipping layers to India's bounding box...")
world_clip = gpd.clip(world, bbox)
rivers_clip = gpd.clip(rivers, bbox)
lakes_clip = gpd.clip(lakes, bbox)

if "scalerank" in rivers_clip.columns:
    rivers_clip = rivers_clip[rivers_clip["scalerank"] <= 8]


# 3. Helper to render borderless, exact-pixel PNGs
def render_layer(filename: str, bg_color: str, land_color: str, border_color: str, water_color: str):
    fig = plt.figure(figsize=(24, 24), dpi=100)  # 2400 x 2400 pixels
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg_color)
    ax.set_xlim(MIN_LON, MAX_LON)
    ax.set_ylim(MIN_LAT, MAX_LAT)
    ax.axis("off")

    world_clip.plot(ax=ax, color=land_color, edgecolor=border_color, linewidth=1.2)

    if "strokeweig" in rivers_clip.columns:
        widths = rivers_clip["strokeweig"].fillna(0.5) * 2.8
    else:
        widths = 1.5

    rivers_clip.plot(ax=ax, color=water_color, linewidth=widths, capstyle="round")
    lakes_clip.plot(ax=ax, color=water_color)

    plt.savefig(filename, dpi=100, facecolor=bg_color)
    plt.close(fig)
    print(f"Saved {filename}")


# 4. Generate map.png and mask.png
render_layer(
    filename="map.png",
    bg_color="#1b3b48",
    land_color="#2e3b32",
    border_color="#4f6356",
    water_color="#2a85b8",
)

render_layer(
    filename="mask.png",
    bg_color="#000000",
    land_color="#000000",
    border_color="#000000",
    water_color="#ffffff",
)

