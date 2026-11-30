# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pillow>=11",
# ]
# ///
"""Gemini の画像モデル（既定 gemini-nano-banana-2.1）で画像を生成・編集する。

API は CLI に任せる。本家の gemini-api（google-gemini/gemini-api-cli、Gemini API と GEMINI_API_KEY）が
入っていればそれを、無ければ gmn（yasuguin/gmn-cli、Gemini API か Vertex AI）を使う。gmn の backend・project・
認証は gmn の解決順（フラグ・環境変数・~/.config/gmn/config.yaml）で決まり、ここでは固定しない。
このスクリプトは CLI の前後だけを持つ: 透過用の緑背景の指示、写真のトーン補正、背景の切り抜き、保存先の決定。
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image
from photo_tone import photo_tone  # 同じ scripts/ にある。uv run はスクリプトのディレクトリを import 先に含める

DEFAULT_MODEL = "gemini-nano-banana-2.1"
REF_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".heif"}
GREEN_SCREEN = (
    " Place the subject on a solid bright green background (#00FF00)."
    " The background must be a single flat green color with no gradients, shadows, or variation."
)
INSTALL_HINT = (
    "gemini-api も gmn も見つからない。どちらかを入れる: "
    'gmn は mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"、'
    "gemini-api は https://github.com/google-gemini/gemini-api-cli"
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Gemini の画像モデルで画像を生成・編集する（gemini-api か gmn を呼ぶ）")
    p.add_argument("prompt")
    p.add_argument("-o", "--output", help="出力ファイル名（拡張子なし）。既定 image-<時刻>")
    p.add_argument("-d", "--dir", default=".", help="出力先ディレクトリ")
    p.add_argument("-a", "--aspect", help="縦横比（1:1, 3:2, 2:3, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 など）")
    p.add_argument("-s", "--size", default="1K", choices=["1K", "2K", "4K"])
    p.add_argument("-m", "--model", default=DEFAULT_MODEL)
    p.add_argument("-r", "--ref", action="append", default=[], help="参照画像（14 枚まで。複数回指定できる）")
    p.add_argument("-t", "--transparent", action="store_true", help="緑の背景で生成し、背景を透過した PNG にする")
    p.add_argument("--photo", action="store_true", help="写真・実写風のとき付ける。黒つぶれを抜くトーン補正（photo_tone.py）をかける")
    return p.parse_args()


def gemini_cli() -> str:
    for cli in ("gemini-api", "gmn"):
        if shutil.which(cli):
            return cli
    sys.exit(INSTALL_HINT)


def remove_green_background(path: Path) -> None:
    """左上 4x4 の最頻色を背景色とみなして透過し、縁の緑かぶりを抑え、余白を切り詰める。"""
    img = Image.open(path).convert("RGBA")
    corner = img.crop((0, 0, 4, 4)).getcolors(16)
    key = max(corner, key=lambda c: c[0])[1][:3] if corner else (0, 255, 0)
    pixels = []
    for r, g, b, a in img.getdata():
        distance = ((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2) ** 0.5
        # 0.25 / 0.08 は ffmpeg colorkey の similarity / blend と同じ比率（最大距離 441 に対する割合）
        if distance < 441 * 0.25:
            pixels.append((r, g, b, 0))
            continue
        alpha = a if distance > 441 * 0.33 else int(a * (distance - 441 * 0.25) / (441 * 0.08))
        pixels.append((r, min(g, max(r, b)), b, alpha))
    img.putdata(pixels)
    bbox = img.getbbox()
    (img.crop(bbox) if bbox else img).save(path)


def main() -> None:
    args = parse_args()
    if len(args.ref) > 14:
        sys.exit("参照画像は 14 枚まで")
    for ref in args.ref:
        if Path(ref).suffix.lower() not in REF_SUFFIXES:
            sys.exit(f"参照画像の形式に未対応: {ref}（PNG / JPEG / WebP / HEIC / HEIF）")
    cli = gemini_cli()
    prompt = args.prompt + (GREEN_SCREEN if args.transparent else "")
    out_dir = Path(args.dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{args.output or f'image-{time.strftime('%Y%m%d-%H%M%S')}'}.png"
    print(f"[image-gen] {cli} | {args.model} | {args.size}{' | ' + args.aspect if args.aspect else ''} | refs {len(args.ref)}", file=sys.stderr)

    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.png"
        # 応答待ちで止まらないよう --timeout を必ず付ける（CLI には既定の期限が無い）。CLI は最終の 1 枚だけを書く
        command = [cli, "image", prompt, "--model", args.model, "--image-size", args.size, "--out", str(raw), "--timeout", "5m"]
        if args.aspect:
            command += ["--aspect-ratio", args.aspect]
        for ref in args.ref:
            command += ["-i", ref]
        result = subprocess.run(command, stdout=subprocess.DEVNULL)
        if result.returncode != 0:
            sys.exit(result.returncode)  # 直し方は CLI が stderr に出している
        # CLI は応答の MIME のまま書くので、Pillow で開いて PNG に揃える
        img = Image.open(raw)
        (photo_tone(img) if args.photo else img).save(path)
    if args.transparent:
        remove_green_background(path)
    print(path)


if __name__ == "__main__":
    main()
