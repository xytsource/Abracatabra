from functools import lru_cache
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).parent / "assets" / "wizard"
POSES = ("idle", "blink", "loaded", "focus", "cast", "success", "error", "grumpy")

MESSAGES = {
    "idle": "Awaiting ingredients.",
    "loading": "Let's see what we have...",
    "loaded": "A worthy ingredient.",
    "cast": "Abracatabra!",
    "success": "Purrfect. Another masterpiece.",
    "error": "I meant to do that.",
}


def pose(state="idle", frame=0):
    if state == "idle":
        return "blink" if frame % 24 in (21, 22) else "idle"
    if state == "loading":
        return "loaded" if frame % 10 < 7 else "focus"
    if state == "loaded":
        return "loaded" if frame % 18 < 15 else "idle"
    if state == "cast":
        return "focus" if frame % 6 < 3 else "cast"
    if state == "success":
        return "success"
    if state == "error":
        return "error" if frame < 14 or frame % 12 < 8 else "grumpy"
    return "idle"


@lru_cache(maxsize=len(POSES))
def frame_image(name):
    if name not in POSES:
        name = "idle"
    with Image.open(ASSETS / f"{name}.png") as image:
        return image.convert("RGBA")


def wizard(state="idle", frame=0):
    return frame_image(pose(state, frame)).copy()
