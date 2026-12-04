BOARD_SIZE = 640
PADDING_X = 40
PADDING_Y = 20
SIDEBAR_WIDTH = 240

WINDOW_WIDTH = PADDING_X * 2 + BOARD_SIZE + SIDEBAR_WIDTH  # 960
WINDOW_HEIGHT = PADDING_Y * 2 + BOARD_SIZE                 # 680

TILE_COLORS = {
    "White":      (240, 240, 235),
    "Orange":     (240, 135, 35),
    "Magenta":    (205, 65, 190),
    "Light Blue": (115, 195, 245),
    "Yellow":     (245, 215, 55),
    "Lime":       (145, 220, 55),
    "Pink":       (245, 155, 185),
    "Gray":       (85, 90, 100),
    "Light Gray": (175, 180, 185),
    "Cyan":       (35, 170, 175),
    "Purple":     (115, 65, 175),
    "Blue":       (50, 90, 205),
    "Brown":      (135, 85, 50),
    "Green":      (45, 125, 60),
    "Red":        (210, 55, 55),
    "Black":      (35, 35, 40),
}

ROUND_DURATION_MS = 10000
MOVE_INTERVAL_MS = 150