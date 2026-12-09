"""指定した秒数のフレームを切り出す。

候補確認: uv run --no-project frames.py <workdir> --check 22 40 72
  → <workdir>/check.jpg（秒数入りのタイル）を作る。これを見て完成したスライドの瞬間か確かめる
本番:     uv run --no-project frames.py <workdir> 2 22 82 ...
  → <workdir>/img/NNNN.png（動画の元解像度・可逆）を作り直す。ファイル名は秒数 4 桁
     img/ はスライドなどへ転用する原本なので、縮小も非可逆圧縮もしない。軽量化は build.py の埋め込み時だけ行う
"""

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def grab(video: Path, sec: int, out: Path, vf: str) -> None:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(sec), "-i", str(video),
         "-frames:v", "1", "-vf", vf, "-q:v", "4", str(out)],
        capture_output=True, text=True,
    )
    if result.returncode != 0 or not out.exists():
        sys.exit(f"{sec}s の切り出しに失敗: {result.stderr.strip()}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("workdir")
    parser.add_argument("seconds", nargs="+", type=int)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    workdir = Path(args.workdir).expanduser()
    video = workdir / "video.mp4"
    if not video.exists():
        sys.exit(f"{video} が無い。先に fetch.py を実行する")
    seconds = sorted(set(args.seconds))

    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            label = "scale=640:-1,drawtext=text='{s}s':fontsize=40:fontcolor=red:box=1:boxcolor=white@0.7:x=8:y=8"
            for s in seconds:
                grab(video, s, Path(tmp) / f"{s:05d}.jpg", label.format(s=s))
            cols = min(4, len(seconds))
            rows = math.ceil(len(seconds) / cols)
            subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-pattern_type", "glob",
                 "-i", f"{tmp}/*.jpg", "-vf", f"scale=480:-1,tile={cols}x{rows}", "-frames:v", "1",
                 str(workdir / "check.jpg")],
                check=True,
            )
        print(workdir / "check.jpg")
        return

    img = workdir / "img"
    shutil.rmtree(img, ignore_errors=True)
    img.mkdir()
    for s in seconds:
        grab(video, s, img / f"{s:04d}.png", "null")
    print(f"{len(seconds)} 枚 → {img}")


if __name__ == "__main__":
    main()
