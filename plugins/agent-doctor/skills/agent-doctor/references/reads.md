# 読み込みの無駄

skill のスクリプトや指示文が、作業に不要なものを読ませて件数・出力・コンテキスト・時間を膨らませている箇所を見つけて直す。膨らんだ出力は、そのまま次の判断材料になる。そのため、同じ指摘が worktree の数だけ並ぶと、修正量まで多く見える（ある repo では、worktree を除外すると CSS を点検する skill の出力が 13,489 行から 94 行になった）。

基準は「main の作業ツリーで管理しているものだけを読む」とする。下位の worktree・clone（`.git` を持つディレクトリ）や、`node_modules`・build の出力は、どの skill の作業でも読まない。

## 1. スクリプトの走査

機械的に防いでいるもの: `tests/test_skill_scripts_skip_nested_repos.py` が、ディレクトリを再帰的にたどるのに下位の `.git` を除外しないスクリプトを失敗させる。repo ではない場所（ログ・skill のフォルダ・展開した Office ファイル）をたどるスクリプトは、そのテストの `NOT_A_REPO` にたどる場所を理由として記載し、対象から外す。

テストでは検出できず、実測で確認するもの:

- worktree を持つ repo（`git worktree list` が 2 行以上）でスクリプトを実行し、出力に `worktrees/` や `node_modules/` のパスが含まれるかを grep で確認する。件数は、それらを除いた数と比較する。
- `rg --files` は隠しディレクトリを既定で読まないため `.claude/worktrees/` は対象外になるが、隠しディレクトリでない場所に置いた clone は読む。`grep -r` と `find` は隠しディレクトリも読む。
- 実行する前に、スクリプトの書き込み先を確認する。確認のために実行しただけで repo にファイルを作成するものがある（利用者ガイドを書く skill は `docs/UserGuide.md` を書き出す）。作成した場合は削除する。

修正方法: `os.walk` の `dirnames` から、`node_modules` などの除外対象と、`.git` を持つ下位のディレクトリを取り除く。`rglob("*")` で一度すべてたどってから除外する形は、除外する前に全体を読んでしまうため使わない。repo 全体が対象なら `git ls-files` を使ってもよい（追跡していない worktree は出力されない）。

## 2. 指示文が招く読み込み

instruction file や skill の本文から、毎回の作業に不要な読み込みを指示している文を探す。

```bash
rg -n '全部読|すべて読|まず.{0,20}読んで|grep -r|find \. ' <instruction file と skill の正本>
```

- 「まず README と docs を全部読む」のような一括読み込みの指示は、分岐ごとのポインタに変える（その分岐に入ったときだけ読む）。配置方法は `writing-for-agents` の information hierarchy に従う。
- 除外なしの `grep -r` や `find .` を手順に書いている箇所は、`rg`（`.gitignore` と隠しディレクトリを除外する）か `git ls-files` に変える。
- 大きなログや生成物を丸ごと `Read` や `cat` で読ませる手順は、`rg` で絞り込む手順や `limit` を付ける手順に変える。

会話ログで裏付けを取る場合は、worktree や `node_modules` 内のパスを含むツールの結果を数える。worktree 内で作業したセッションも該当するため、件数は手掛かりとして使い、1〜2 件を開いて「読んだのに使っていない」かどうかを確認する。

```bash
rg -c '/\.claude/worktrees/|/node_modules/' ~/.claude/projects/<project>/*.jsonl | sort -t: -k2 -nr | head
```
