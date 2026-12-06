"""Export the Alfred puppet to ordinary straight-alpha PNG atlases."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from portrait import HEAD, portrait
from relief_face import H, W, ReliefFace

ROOT = Path(__file__).resolve().parent
FPS = 24
COLS = 8


def rgba(frame):
    alpha = frame[:, :, 3:4].astype(np.float32)
    colors = frame[:, :, 2::-1].astype(np.float32) * 255 / np.maximum(alpha, 1)
    return Image.fromarray(np.concatenate((colors.clip(0, 255), alpha), axis=2).round().astype(np.uint8))


def export():
    assets = ROOT / "sprites"
    assets.mkdir(exist_ok=True)
    puppet = ReliefFace(portrait(), HEAD)
    clips = {}
    for name, count, loop in (("idle", 48, True), ("speak", 48, True),
                              ("blink", 16, False), ("monocle", 52, False)):
        atlas = Image.new("RGBA", (W * COLS, H * math.ceil(count / COLS)))
        for i in range(count):
            phase = i / (count if loop else count - 1)
            arc = math.sin(math.pi * phase) ** 2
            jaw = abs(math.sin(4 * math.pi * phase)) ** 1.5 if name == "speak" else 0
            blink = arc ** 2 if name == "blink" else 0
            elapsed = 1.45 + phase * 2.1 if name == "monocle" else -1
            frame = rgba(puppet.frame(arc * 1.15, jaw, blink, elapsed))
            atlas.paste(frame, (i % COLS * W, i // COLS * H))
        atlas.save(assets / (name + ".png"))
        clips[name] = dict(file="sprites/" + name + ".png", frames=count, loop=loop)
    manifest = dict(frameWidth=W, frameHeight=H, columns=COLS, fps=FPS, clips=clips)
    (ROOT / "animations.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    export()
