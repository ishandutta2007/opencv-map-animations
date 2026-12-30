import cv2
import numpy as np
from tqdm import tqdm


def ease_in_out_cubic(t: float) -> float:
    """Smooth acceleration and deceleration curve for camera movement."""
    return 4 * t**3 if t < 0.5 else 1 - (-2 * t + 2)**3 / 2


def create_synthetic_map(width: int, height: int):
    """Creates a terrain map, a river mask, and a flow-distance field.

    Replace this function with cv2.imread() if using your own map + mask.
    """
    # 1. Generate organic terrain background (earthy greens/browns)
    np.random.seed(42)
    noise = np.random.randint(0, 40, (height // 16, width // 16), dtype=np.uint8)
    terrain_tex = cv2.resize(noise, (width, height), interpolation=cv2.INTER_CUBIC)
    
    base_map = np.zeros((height, width, 3), dtype=np.uint8)
    base_map[:, :, 0] = 45 + terrain_tex // 2   # B
    base_map[:, :, 1] = 85 + terrain_tex        # G
    base_map[:, :, 2] = 55 + terrain_tex // 2   # R

    # 2. Define a winding river path (x, y control points)
    y_pts = np.linspace(-50, height + 50, 400)
    x_pts = (width * 0.5) + np.sin(y_pts * 0.006) * 260 + np.cos(y_pts * 0.015) * 90
    river_pts = np.column_stack((x_pts, y_pts)).astype(np.int32)

    # 3. Create river mask and banks
    river_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.polylines(river_mask, [river_pts], isClosed=False, color=255, thickness=110)
    
    # Soften mask edges for natural shoreline blending
    river_mask_blur = cv2.GaussianBlur(river_mask, (21, 21), 0)
    alpha_mask = (river_mask_blur / 255.0)[:, :, np.newaxis]

    # Draw sandy riverbanks around the river
    bank_mask = cv2.dilate(river_mask, np.ones((25, 25), np.uint8), iterations=1)
    bank_blur = cv2.GaussianBlur(bank_mask, (31, 31), 0) / 255.0
    sand_color = np.array([110, 145, 165], dtype=np.float32)
    base_map = (base_map * (1 - bank_blur[:, :, None] * 0.6) + 
                sand_color * (bank_blur[:, :, None] * 0.6)).astype(np.uint8)

    # 4. Paint base deep water texture inside the river channel
    water_base = np.zeros((height, width, 3), dtype=np.uint8)
    water_base[:, :, 0] = 140 + (terrain_tex // 2)  # Deep blue
    water_base[:, :, 1] = 95 + (terrain_tex // 3)   # Teal tint
    water_base[:, :, 2] = 30                        # Low red

    # Composite static water onto base map
    composed_map = (base_map * (1 - alpha_mask) + water_base * alpha_mask).astype(np.uint8)

    # 5. Create a flow-coordinate map (approximates distance along the river)
    # Used to make waves travel downstream along the river's curve
    grid_y, grid_x = np.mgrid[0:height, 0:width].astype(np.float32)
    flow_dist = grid_y + np.sin(grid_x * 0.01) * 40.0

    return composed_map, alpha_mask, flow_dist


def animate_river_layer(
    base_map: np.ndarray,
    alpha_mask: np.ndarray,
    flow_dist: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
    frame_idx: int,
    fps: int
) -> np.ndarray:
    """Applies UV displacement ripples and travelling specular highlights to water."""
    t = frame_idx / fps

    # 1. Calculate multi-frequency wave distortion for UV remapping
    wave_1 = np.sin(flow_dist * 0.08 - t * 4.5) * 3.5
    wave_2 = np.cos(grid_x * 0.06 + flow_dist * 0.04 - t * 3.0) * 2.0
    
    # Mask displacement so land stays 100% static
    mask_2d = alpha_mask[:, :, 0]
    map_x = (grid_x + (wave_1 + wave_2) * mask_2d).astype(np.float32)
    map_y = (grid_y + (wave_2 * 0.8) * mask_2d).astype(np.float32)

    # Remap pixels to create liquid distortion
    displaced = cv2.remap(
        base_map, map_x, map_y,
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REFLECT_101
    )

    # 2. Generate travelling surface foam / light-shimmer lines
    shimmer_wave = np.sin(flow_dist * 0.12 - t * 5.0 + np.sin(grid_x * 0.04) * 2.5)
    # Isolate sharp wave crests
    crests = np.clip((shimmer_wave - 0.72) / 0.28, 0, 1) ** 2
    
    # Fade shimmer near the shallow riverbanks (strongest in center of channel)
    center_weight = np.clip((mask_2d - 0.3) / 0.7, 0, 1)
    shimmer_intensity = (crests * center_weight * 55.0)[:, :, np.newaxis]

    # Add bright cyan-white highlights onto the displaced water
    animated_frame = np.clip(
        displaced.astype(np.float32) + shimmer_intensity * np.array([1.0, 0.95, 0.8]),
        0, 255
    ).astype(np.uint8)

    return animated_frame


def render_camera(
    canvas: np.ndarray,
    cam_x: float,
    cam_y: float,
    zoom: float,
    out_w: int,
    out_h: int
) -> np.ndarray:
    """Applies sub-pixel affine camera pan and zoom."""
    M = np.array([
        [zoom, 0, (out_w / 2.0) - (cam_x * zoom)],
        [0, zoom, (out_h / 2.0) - (cam_y * zoom)]
    ], dtype=np.float32)

    return cv2.warpAffine(
        canvas, M, (out_w, out_h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0)
    )


def main():
    # Master canvas resolution (higher than output for crisp zooming)
    CANVAS_W, CANVAS_H = 1920, 1920
    # Final video output resolution
    OUT_W, OUT_H = 1280, 720
    FPS = 30
    DURATION_SEC = 6
    TOTAL_FRAMES = FPS * DURATION_SEC
    OUTPUT_FILE = "river_map_animation.mp4"

    print("Building map assets...")
    # base_map, alpha_mask, flow_dist = create_synthetic_map(CANVAS_W, CANVAS_H)
    countryname = "India"
    base_map = cv2.imread(f"{countryname}_map.png")
    print(f"Read {countryname}_map.png...")

    raw_mask = cv2.imread(f"{countryname}_mask.png", cv2.IMREAD_GRAYSCALE)
    print(f"Read {countryname}_mask.png...")
    # Soften edges slightly for smooth water transitions
    mask_blur = cv2.GaussianBlur(raw_mask, (7, 7), 0)
    alpha_mask = (mask_blur / 255.0)[:, :, np.newaxis]
    # Create flow field (you can customize direction per river basin later)
    h, w = raw_mask.shape

    grid_y, grid_x = np.mgrid[0:h, 0:w].astype(np.float32)
    flow_dist = (grid_x + grid_y) * 0.7  # Flows generally NW -> SE toward the Bay of Bengal

    # river_mask = cv2.imread("mask.png", cv2.IMREAD_GRAYSCALE)
    # print("Read mask.png...")
    # grid_y, grid_x = np.mgrid[0:CANVAS_H, 0:CANVAS_W].astype(np.float32)

    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(OUTPUT_FILE, fourcc, FPS, (OUT_W, OUT_H))

    # Camera keyframe start & end states (panning down the river while zooming in)
    start_cam = (CANVAS_W * 0.5, CANVAS_H * 0.28, 0.35)  # (x, y, zoom)
    end_cam   = (CANVAS_W * 0.52, CANVAS_H * 0.72, 0.35)

    print(f"Rendering {TOTAL_FRAMES} frames to {OUTPUT_FILE}...")
    for frame_idx in tqdm(range(TOTAL_FRAMES), desc="Rendering", unit="frame"):
        progress = frame_idx / (TOTAL_FRAMES - 1)
        eased_t = ease_in_out_cubic(progress)

        # Interpolate camera parameters
        cam_x = start_cam[0] + (end_cam[0] - start_cam[0]) * eased_t
        cam_y = start_cam[1] + (end_cam[1] - start_cam[1]) * eased_t
        zoom  = start_cam[2] + (end_cam[2] - start_cam[2]) * eased_t

        # Step 1: Animate the river water on the master map
        animated_map = animate_river_layer(
            base_map, alpha_mask, flow_dist, grid_x, grid_y, frame_idx, FPS
        )

        # Step 2: Apply virtual camera pan & zoom
        final_frame = render_camera(animated_map, cam_x, cam_y, zoom, OUT_W, OUT_H)

        writer.write(final_frame)

    writer.release()
    print("Done!")


if __name__ == "__main__":
    main()
