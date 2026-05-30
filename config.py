from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"
SOUNDS_DIR = BASE_DIR / "sounds"
SCORE_FILE = BASE_DIR / "scores.json"

WIDTH = 900
HEIGHT = 600
FPS = 60

ROUND_SECONDS = 9
POINTS_PER_HIT = 10
HITS_TO_SHOW = 9

BG = (32, 44, 36)       # original (98, 112, 135)
GREEN = (140, 226, 52)
RED = (164, 0, 0)

IMAGE_SCALE = 0.7
UI_SCALE = 0.7

# alt + 7
AUTO_CLICKER_HITS_PER_SECOND = 50