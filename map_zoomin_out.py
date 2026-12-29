import cv2
import numpy as np

# 1. Load your high-resolution map image
map_img = cv2.imread("map.png")
if map_img is None:
    # Fallback blank canvas if map.png is missing
    map_img = np.full((1080, 1920, 3), (30, 35, 40), dtype=np.uint8)

h, w = map_img.shape[:2]

# 2. Define pixel waypoints (x, y) on the map
waypoints = np.array([
    [300, 800],
    [650, 620],
    [1050, 680],
    [1450, 350]
], dtype=np.float32)

# Interpolate smooth path points across total frames
fps = 30
duration_sec = 5
total_frames = fps * duration_sec

# Parameterize by cumulative segment distance for constant speed
dists = np.linalg.norm(np.diff(waypoints, axis=0), axis=1)
cum_dist = np.insert(np.cumsum(dists), 0, 0)
target_dists = np.linspace(0, cum_dist[-1], total_frames)

path_x = np.interp(target_dists, cum_dist, waypoints[:, 0])
path_y = np.interp(target_dists, cum_dist, waypoints[:, 1])
path_points = np.column_stack((path_x, path_y)).astype(np.int32)

# 3. Initialize VideoWriter
out_w, out_h = 1280, 720
fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter("map_animation.mp4", fourcc, fps, (out_w, out_h))

for i in range(total_frames):
    frame = map_img.copy()

    # Draw traveled route up to current frame
    if i > 0:
        cv2.polylines(
            frame,
            [path_points[: i + 1]],
            isClosed=False,
            color=(0, 215, 255),
            thickness=5,
            lineType=cv2.LINE_AA,
        )

    # Draw current head marker
    curr_pt = tuple(path_points[i])
    cv2.circle(frame, curr_pt, 10, (0, 80, 255), -1, lineType=cv2.LINE_AA)
    cv2.circle(frame, curr_pt, 14, (255, 255, 255), 2, lineType=cv2.LINE_AA)

    # 4. Smooth camera pan & zoom centered near the moving marker
    zoom = 1.2 + 0.3 * (i / total_frames)  # Gradual zoom from 1.2x to 1.5x
    cx, cy = curr_pt

    # Affine transformation matrix to center and scale viewport
    M = np.array([
        [zoom, 0, out_w / 2 - cx * zoom],
        [0, zoom, out_h / 2 - cy * zoom]
    ], dtype=np.float32)

    viewport = cv2.warpAffine(
        frame, M, (out_w, out_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE
    )

    writer.write(viewport)
    cv2.imshow("Map Animation", viewport)
    if cv2.waitKey(1) & 0xFF == 27:
        break

writer.release()
cv2.destroyAllWindows()
