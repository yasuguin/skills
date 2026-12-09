"""YouTube 動画のメタ情報・字幕・映像を取得し、字幕テキストと目次用タイル画像を作る。

使い方: uv run --no-project fetch.py <URL> [--out-root DIR]
出力先: <out-root>/<動画ID>/ に meta.json, transcript.txt, video.mp4, sheets/sheet_N.jpg
out-root の既定は一時ディレクトリの watchless/。最後の行に作業ディレクトリの絶対パスを出力する。
"""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"失敗: {' '.join(cmd[:3])} ...\n{result.stderr.strip()[-2000:]}")
    return result.stdout


def pick_sub_lang(info: dict) -> tuple[str, bool]:
    """手動字幕の日本語 → 自動字幕の日本語 → 元言語の自動字幕 → 英語の順で選ぶ。"""
    manual = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    for lang in ("ja", "ja-JP"):
        if lang in manual:
            return lang, False
    for lang in ("ja-orig", "ja"):
        if lang in auto:
            return lang, True
    orig = [k for k in auto if k.endswith("-orig")]
    if orig:
        return orig[0], True
    for lang in ("en", "en-US"):
        if lang in manual:
            return lang, False
        if lang in auto:
            return lang, True
    sys.exit("字幕が見つからない。この動画は字幕なしのため watchless では要約できない")


def write_transcript(sub_path: Path, out: Path, chunk_ms: int = 20000) -> int:
    data = json.loads(sub_path.read_text())
    lines, buf, start = [], "", None
    for event in data.get("events", []):
        text = "".join(s.get("utf8", "") for s in event.get("segs", [])).replace("\n", " ")
        if not text.strip():
            continue
        if start is None:
            start = event["tStartMs"]
        buf += text
        if event["tStartMs"] - start > chunk_ms:
            lines.append(f"[{start // 60000:02d}:{start // 1000 % 60:02d}] {buf.strip()}")
            buf, start = "", None
    if buf and start is not None:
        lines.append(f"[{start // 60000:02d}:{start // 1000 % 60:02d}] {buf.strip()}")
    out.write_text("\n".join(lines))
    return len(lines)


def default_out_root() -> str:
    """作業ディレクトリは一時ディレクトリに置く。仕上がりの保存先が git の repo でも、動画の中間物や原本の PNG を混ぜないため。"""
    return str(Path(tempfile.gettempdir()) / "watchless")


def check_ffmpeg() -> None:
    """mise の ffmpeg（既定のソースビルド）は必要な機能が欠けていることがある。
    内蔵の av1 デコーダはハードウェア復号専用なので、AV1 はソフトウェア復号のライブラリの有無で見る。"""
    def listing(kind: str) -> set[str]:
        out = subprocess.run(["ffmpeg", "-hide_banner", f"-{kind}"], capture_output=True, text=True).stdout
        return {line.split()[1] for line in out.splitlines() if len(line.split()) > 1}

    filters, encoders, decoders = listing("filters"), listing("encoders"), listing("decoders")
    missing = [name for name, ok in [
        ("drawtext フィルタ（目次シートと --check の時刻ラベル）", "drawtext" in filters),
        ("libwebp エンコーダ（build.py の WebP 埋め込み）", "libwebp" in encoders),
        ("AV1 のソフトウェアデコーダ libdav1d / libaom-av1（yt-dlp が AV1 を選んだときの切り出し）",
         bool({"libdav1d", "libaom-av1"} & decoders)),
    ] if not ok]
    if missing:
        sys.exit("ffmpeg に次の機能が無い:\n" + "\n".join(f"- {m}" for m in missing)
                 + f"\n使っている ffmpeg: {shutil.which('ffmpeg')}\n"
                 "mise の `conda:ffmpeg`（conda-forge 版。3 つともそろう）に替える: `mise use -g conda:ffmpeg` と `mise uninstall ffmpeg`")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--out-root", help="既定は一時ディレクトリの watchless/")
    args = parser.parse_args()
    out_root = args.out_root or default_out_root()

    for tool in ("yt-dlp", "ffmpeg"):
        if not shutil.which(tool):
            sys.exit(f"{tool} が無い。`mise use -g {tool}` で入れてから再実行する")
    check_ffmpeg()

    info = json.loads(run(["yt-dlp", "-J", "--no-warnings", args.url]))
    workdir = Path(out_root).expanduser() / info["id"]
    workdir.mkdir(parents=True, exist_ok=True)

    lang, is_auto = pick_sub_lang(info)
    meta = {
        "id": info["id"],
        "title": info.get("title"),
        "channel": info.get("channel"),
        "duration": info.get("duration"),
        "upload_date": info.get("upload_date"),
        "url": info.get("webpage_url"),
        "chapters": info.get("chapters"),
        "description": info.get("description"),
        "subtitle_lang": lang,
        "subtitle_auto": is_auto,
    }
    (workdir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))

    sub_flag = "--write-auto-subs" if is_auto else "--write-subs"
    run(["yt-dlp", "-q", "--no-warnings", sub_flag, "--sub-langs", lang, "--sub-format", "json3",
         "--skip-download", "-o", str(workdir / "subs"), args.url])
    sub_file = next(workdir.glob("subs.*.json3"))
    n = write_transcript(sub_file, workdir / "transcript.txt")

    video = workdir / "video.mp4"
    if not video.exists():
        # スクショは summary.html の拡大表示やスライドへの転用で文字を読むため、1080p まで取る。
        # 720p では画面の小さい文字がにじみ、後から撮り直しになった
        run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*[height<=1080][ext=mp4]/bv*[height<=1080]",
             "--remux-video", "mp4", "-o", str(video), args.url])

    # 1 枚 48 コマ・全体で 2 枚前後に収まる間隔。各コマに再生位置を焼き込む
    duration = info.get("duration") or 600
    interval = max(5, math.ceil(duration / 96))
    sheets = workdir / "sheets"
    shutil.rmtree(sheets, ignore_errors=True)
    sheets.mkdir()
    # fps フィルタは区間の中ほどのフレームを拾うのに区間先頭の時刻を付けるため、表示がずれる。
    # select は元の pts を保つので、焼き込んだ時刻と実際のフレームが一致する
    vf = (f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{interval})',scale=320:-1,"
          "drawtext=text='%{pts\\:hms}':fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6:x=4:y=4,"
          "tile=6x8")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video), "-vf", vf,
         "-fps_mode", "vfr", str(sheets / "sheet_%d.jpg")])

    print(f"title: {meta['title']}")
    print(f"duration: {duration}s / subtitle: {lang} ({'auto' if is_auto else 'manual'}) / transcript lines: {n}")
    print(f"sheets: {len(list(sheets.glob('*.jpg')))} (interval {interval}s)")
    print(workdir)


if __name__ == "__main__":
    main()
