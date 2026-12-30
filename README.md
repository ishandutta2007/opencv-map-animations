<div align="center">

![opencv-map-animations banner](assets/banner.svg)

<p>
  <a href="https://github.com/ishandutta2007/Awesome-Awesome-Awesome"><img src="https://img.shields.io/badge/Awesome-%E2%9C%94-blueviolet?style=flat-square&logo=github" alt="Awesome"/></a>
  <a href="https://discord.gg/jc4xtF58Ve"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord" /></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/OpenCV-4.11-5C3EE8?style=flat-square&logo=opencv&logoColor=white" alt="OpenCV"/>
  <img src="https://img.shields.io/badge/GeoPandas-1.2-139C5A?style=flat-square" alt="GeoPandas"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License"/>
  <a href="https://github.com/ishandutta2007"><img alt="GitHub followers" src="https://img.shields.io/github/followers/ishandutta2007?label=Follow" /></a>
</p>

**Create cinematic Python map animations, flowing river water effects, and smooth OpenCV camera pan/zoom videos from Natural Earth vector data.**

</div>

---

## ✨ Overview

**opencv-map-animations** is a lightweight Python toolkit for geographic data visualization and automated map video generation. Whether you are building documentary-style map flyovers, animated river basin visualizations, or route-tracking overlays, this repository provides a clean pipeline from Natural Earth shapefiles to rendered `.mp4` video.

## 🚀 Key Features

- 🗺️ **Vector-to-Raster Map & Water Mask Generation (`dowload_map.py`)**
  - Reads Natural Earth 10m vector data directly from local `.zip` archives using `geopandas` (no manual unzipping required).
  - Clips countries, rivers, and lakes to a target country's political borders (configured for `India` by default).
  - Renders borderless `2400×2400` PNGs: a styled color map (`India_map.png`) and a binary water mask (`India_mask.png`).
- 🌊 **Animated River Water & Eased Camera Pan/Zoom (`river_animation.py`)**
  - Applies multi-frequency UV displacement (`cv2.remap`) masked strictly to water pixels so terrain remains crisp and static.
  - Adds travelling surface foam and specular shimmer crests along a configurable flow-distance field.
  - Renders smooth sub-pixel affine camera pan and zoom (`cv2.warpAffine`) with cubic easing (`ease_in_out_cubic`) to `river_map_animation.mp4` (`1280×720`, 30 FPS, 6 seconds).
  - Includes a built-in `create_synthetic_map()` generator for testing procedural terrain and rivers without external map assets.
- 📍 **Waypoint Route Tracking Animation (`map_zoomin_out.py`)**
  - Animates a constant-speed route across pixel waypoints with a glowing head marker and progressive polyline trail.
  - Tracks the moving marker with a smooth zooming viewport (`1.2x` to `1.5x`) and exports `map_animation.mp4` (`1280×720`, 30 FPS, 5 seconds).

## 📁 Repository Structure

```text
opencv-map-animations/
├── assets/
│   └── banner.svg                  # Animated SVG banner
├── dowload_map.py                  # Generates <country>_map.png and <country>_mask.png from Natural Earth data
├── river_animation.py              # Renders animated river water + eased camera pan/zoom to MP4
├── map_zoomin_out.py               # Renders a waypoint route animation with camera tracking
├── ne_data/                        # Natural Earth 10m ZIP archives
│   ├── ne_10m_admin_0_countries.zip
│   ├── ne_10m_rivers_lake_centerlines.zip
│   └── ne_10m_lakes.zip
├── requirements.txt                # Python dependencies
└── LICENSE                         # MIT License
```

## 🛠️ Installation

1. **Clone the repository** and navigate into it:

   ```bash
   git clone https://github.com/ishandutta2007/opencv-map-animations.git
   cd opencv-map-animations
   ```

2. **Create and activate a virtual environment** (recommended):

   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

   Core dependencies: `geopandas`, `matplotlib`, `numpy`, `opencv-python`, `tqdm`.

## 🌍 Data Setup

`dowload_map.py` expects the following Natural Earth 10m ZIP archives in `ne_data/`:

- `ne_data/ne_10m_admin_0_countries.zip`
- `ne_data/ne_10m_rivers_lake_centerlines.zip`
- `ne_data/ne_10m_lakes.zip`

If they are missing, download them from [Natural Earth](https://www.naturalearthdata.com/) (Admin 0 – Countries, Rivers + lake centerlines, and Lakes) and place the `.zip` files in `ne_data/`.

## 🎬 Usage

### 1. Generate Map & Water Mask

```bash
python dowload_map.py
```

This creates:
- `India_map.png` — styled `2400×2400` map
- `India_mask.png` — matching `2400×2400` black-and-white water mask

### 2. Render River & Camera Animation

```bash
python river_animation.py
```

This reads `India_map.png` and `India_mask.png`, animates water ripples and shimmer, pans/zooms the camera, and outputs `river_map_animation.mp4`.

### 3. Render Waypoint Route Animation

```bash
python map_zoomin_out.py
```

This loads `map.png` (or falls back to a blank `1920×1080` canvas if `map.png` is not present), animates a route across the configured `waypoints`, previews it in an OpenCV window (press `Esc` to exit early), and writes `map_animation.mp4`.

## 🎨 Customization

- **Change Target Country**: Update `countryname` in both `dowload_map.py` (matching the `ADMIN` column in Natural Earth's countries dataset) and `river_animation.py`.
- **Map Styling**: Adjust `bg_color`, `land_color`, `border_color`, and `water_color` in `dowload_map.py`.
- **River Flow Direction**: Modify `flow_dist` in `river_animation.py` (currently `(grid_x + grid_y) * 0.7` for NW → SE flow).
- **Camera Path & Output**: Edit `start_cam`, `end_cam`, `OUT_W`, `OUT_H`, `FPS`, and `DURATION_SEC` in `river_animation.py`.
- **Synthetic Mode**: Uncomment `create_synthetic_map(CANVAS_W, CANVAS_H)` in `river_animation.py` to generate procedural terrain and a winding river without external files.

## 📈 Star History

[![Star History Chart](https://www.star-history.com/svg?repos=ishandutta2007/opencv-map-animations&type=date&legend=top-left)](https://www.star-history.com/#ishandutta2007/opencv-map-animations&type=date&legend=top-left)

## 💖 Support

Thank you for checking out **opencv-map-animations**! If you found this project helpful, please consider giving it a ⭐ **star**, **forking** it, or **sharing** it with others.

If you'd like to support my work, you can also buy me a coffee via [GitHub Sponsors](https://github.com/sponsors/ishandutta2007) ☕.

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

## ⭐ Star History

<a href="https://star-history.com/#ishandutta2007/opencv-map-animations&Timeline" align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ishandutta2007_opencv-map-animations_growth.svg">
    <img alt="Star History Chart" src="assets/ishandutta2007_opencv-map-animations_growth.svg">
  </picture>
</a>
