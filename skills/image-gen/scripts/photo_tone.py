# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow>=11"]
# ///
"""写真の黒つぶれを抜くトーン補正。生成した写真・実写風の画像に毎回かける。

Gemini も GPT Image も、暗部を真っ黒（0〜10 / 255）につぶして細部のコントラストを上げた絵を返しがちで、これが AI 臭さに見える。
「黒を持ち上げて」とプロンプトや 2 回目で頼んでも、6 枚中 1 枚しか変わらなかった（2026-10、gemini-nano-banana-2.1）。
生成をやり直すと絵まで変わるので、決まった変換で黒の底を 22、白の上限を 248 にし、彩度を 8% 落とす。
ふつうのスマホ写真・曇りの日の写真に近い、黒が濃いグレーに浮いた見え方になる。

単体でも使える: uv run photo_tone.py <画像>...（上書き。形式・寸法は保つ）
"""

import sys
from pathlib import Path

from PIL import Image, ImageEnhance

BLACK = 22
WHITE = 248
SATURATION = 0.92
# 出力レベルを BLACK〜WHITE に詰める（入力 0 → 22、255 → 248）
LUT = [round(BLACK + v * (WHITE - BLACK) / 255) for v in range(256)]


def photo_tone(img: Image.Image) -> Image.Image:
    alpha = img.getchannel("A") if img.mode == "RGBA" else None
    rgb = ImageEnhance.Color(img.convert("RGB").point(LUT * 3)).enhance(SATURATION)
    if alpha is not None:
        rgb.putalpha(alpha)
    return rgb


def main() -> None:
    paths = [Path(p) for p in sys.argv[1:]]
    if not paths:
        sys.exit("usage: uv run photo_tone.py <画像>...")
    for path in paths:
        img = Image.open(path)
        options = {"quality": 80} if path.suffix.lower() in {".webp", ".jpg", ".jpeg"} else {}
        photo_tone(img).save(path, **options)
        print(path)


if __name__ == "__main__":
    main()
