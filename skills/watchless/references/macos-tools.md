# macOS の mise 版 yt-dlp の罠

2026-10-14、macOS で watchless の script を通したとき落ちた。
ffmpeg の機能不足（drawtext・libwebp・AV1 の復号）は mise の `conda:ffmpeg` に替えて解消し、fetch.py が最初に確かめる（2026-11-25）。

## 動画本体が 403（mise の yt-dlp）

- mise の yt-dlp 2026.02.04 は字幕とメタは取れるが、動画本体が `HTTP Error 403`。player_client を変えても通らない。
- 最新版を `uvx --from "yt-dlp[default]@latest" yt-dlp`（2026.08.19 で確認）で使うと取れる。
