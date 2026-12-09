"""src.html の img/*（frames.py が作る元解像度の PNG）を WebP に変換して base64 で埋め込み、単一 HTML の summary.html を作る。
完成後は再取得できる中間物（video.mp4・字幕 json3・タイル画像・check.jpg）を消し、
作業ディレクトリをまとめページの日本語タイトル名のフォルダへ rename する。

使い方: uv run --no-project build.py <workdir>
"""

import base64
import html as htmllib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def folder_name(html: str) -> str:
    m = re.search(r"<title>(.*?)\s*— 動画まとめ</title>", html, re.S)
    title = htmllib.unescape(m.group(1)).strip() if m else ""
    name = title.replace("/", "／").lstrip(".").strip()
    if not name:
        sys.exit("src.html の <title>…  — 動画まとめ</title> からタイトルを取れない")
    if len(name.encode()) > 200:
        name = name.encode()[:200].decode(errors="ignore").strip()
    return name


def video_id(workdir: Path) -> str | None:
    try:
        return json.loads((workdir / "meta.json").read_text()).get("id")
    except (OSError, ValueError, AttributeError):
        return None


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("使い方: build.py <workdir>")
    workdir = Path(sys.argv[1]).expanduser()
    src = workdir / "src.html"
    if not src.exists():
        sys.exit(f"{src} が無い")
    html = src.read_text()
    name = folder_name(html)

    missing = [m for m in re.findall(r'src="(img/[^"]+)"', html) if not (workdir / m).exists()]
    if missing:
        sys.exit(f"src.html が参照する画像が無い: {missing}。frames.py の秒数リストと揃える")
    leftover = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if leftover:
        sys.exit(f"テンプレートの未置換プレースホルダーが残っている: {sorted(set(leftover))}")

    # PNG のまま埋め込むと重すぎるので WebP にする。拡大表示で文字が読めるよう、解像度は落とさず
    # quality も高めにする。元の img/*.png は撮り直し・再ビルド・スライドへの転用用に残す
    def to_webp(path: Path) -> bytes:
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
             "-c:v", "libwebp", "-quality", "90", "-f", "webp", "pipe:1"],
            capture_output=True,
        )
        if result.returncode != 0 or not result.stdout:
            sys.exit(f"{path} の WebP 変換に失敗: {result.stderr.decode().strip()}")
        return result.stdout

    def inline(m: re.Match) -> str:
        data = base64.b64encode(to_webp(workdir / m.group(1))).decode()
        return f'src="data:image/webp;base64,{data}"'

    out = workdir / "summary.html"
    out.write_text(re.sub(r'src="(img/[^"]+)"', inline, html))

    (workdir / "video.mp4").unlink(missing_ok=True)
    (workdir / "check.jpg").unlink(missing_ok=True)
    for f in workdir.glob("subs.*"):
        f.unlink()
    shutil.rmtree(workdir / "sheets", ignore_errors=True)

    dest = workdir.parent / name
    if workdir.name != name:
        if dest.exists():
            mine = video_id(workdir)
            if mine is None or video_id(dest) != mine:
                sys.exit(f"同じタイトルの別動画がある: {dest}")
            shutil.rmtree(dest)
        workdir.rename(dest)
        out = dest / out.name

    print(f"{out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
