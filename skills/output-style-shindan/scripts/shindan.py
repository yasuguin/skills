# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown-it-py"]
# ///
"""文書の書き直しが本当に好みに合うかを、Before/After のブラインドテストで診断する道具。

rewrite: 対象の文書を Gemini（gemini-api か gmn）で書き直し、before.md / after.md を作って意味のずれを知らせる
answers: お題ごとに、before.md と after.md をそれぞれ指示書にした依頼文を書き出す。返事はハーネスのサブエージェントが作る（1 回分）
page:    左右を伏せたブラインドテストの HTML と、左右の対応表（key.tsv）を作る
tally:   ユーザーが貼った結果を読み解き、その回と通算の集計を出す
sync-doctor: output-style-doctor が無ければテンプレから作り、shindan に溜めた好みと診断の記録を doctor の references へ写す
"""

import argparse
import html
import concurrent.futures as cf
import os
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

from markdown_it import MarkdownIt

SKILL_DIR = Path(__file__).resolve().parents[1]
REWRITE_PROMPT = SKILL_DIR / "references/rewrite-prompt.md"
# 好みと診断の記録の置き場。既定は skill の references(skill と記録が一緒に動く)。OUTPUT_STYLE_SHINDAN_DIR で外へ出せる
# (配備した写しに書くと配備し直しで消える環境や、公開版を更新しても記録と衝突させたくない環境のため)
def records_dir() -> Path:
    return Path(os.environ.get("OUTPUT_STYLE_SHINDAN_DIR") or SKILL_DIR / "references").expanduser()
# 返事の Markdown は CommonMark で読む。Python の markdown は、番号付きリストの中のコードブロックを地の文にし、番号も 1 に戻した（2026-11-30）
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def gemini_command(model):
    # 本家の gemini-api CLI（google-gemini/gemini-api-cli）が入っていればそれを使う。gmn は本家のフォークで、
    # generate のフラグは本家と同じ。Vertex AI を使うかどうか（--backend）は gmn の解決順（フラグ・環境変数・config）に任せる。
    # ここで固定すると、API キーだけで gmn を使う人が動かない
    for cli in ("gemini-api", "gmn"):
        if shutil.which(cli):
            return [cli, "generate", "--model", model, "--timeout", "5m"]
    sys.exit("gemini-api も gmn も見つからない。ユーザーの承認を取って gmn を入れる: "
             'mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"（または https://github.com/yasuguin/gmn-cli/releases のバイナリ）')


def drift(before, after):
    """書き直しで変わってはいけないものの差を返す。意味の変化そのものは機械では測れないので、手掛かりだけを出す。"""
    def parts(text):
        return {
            "コード": Counter(re.findall(r"`[^`\n]+`", text)),
            "見出し": Counter(l.strip() for l in text.splitlines() if l.startswith("#")),
            "数値": Counter(re.findall(r"\d+", re.sub(r"`[^`]+`", "", text))),
        }
    notes = []
    a, b = parts(before), parts(after)
    for kind in a:
        lost, added = a[kind] - b[kind], b[kind] - a[kind]
        if lost:
            notes.append(f"{kind}が消えた: {', '.join(lost)}")
        if added:
            notes.append(f"{kind}が増えた: {', '.join(added)}")
    fm = lambda t: t.split("\n---\n", 1)[0] if t.startswith("---\n") else ""
    if fm(before) != fm(after):
        notes.append("frontmatter が変わった")
    ratio = len(after) / max(len(before), 1)
    if ratio > 1.1 or ratio < 0.8:
        notes.append(f"長さが {ratio:.0%} になった（毎回読み込む文書なら、増えた分だけ読み込む量も増える）")
    return notes


def cmd_rewrite(args):
    work = Path(args.dir)
    work.mkdir(parents=True, exist_ok=True)
    before = Path(args.target).read_text()
    (work / "before.md").write_text(before)
    (work / "target.txt").write_text(str(Path(args.target).resolve()) + "\n")
    system = Path(args.prompt_file).read_text() if args.prompt_file else REWRITE_PROMPT.read_text()
    if args.extra_file and not Path(args.extra_file).is_file():
        sys.exit(f"--extra-file が無い: {args.extra_file}（好みの記録は 5 の手順で作る。まだ無ければ --extra-file を外す）")
    if args.extra_file:
        system += "\n\n追加の指示（これまでの診断で分かった好み）:\n" + Path(args.extra_file).read_text()
    result = subprocess.run([*gemini_command(args.model), "--system", system, "--stdin"], input=before, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"Gemini の呼び出しに失敗: {result.stderr.strip()[-500:]}")
    after = re.sub(r"^```(?:markdown|md)?\n|\n```\s*$", "", result.stdout.strip()) + "\n"
    (work / "after.md").write_text(after)
    notes = drift(before, after)
    (work / "drift.txt").write_text("".join(n + "\n" for n in notes))
    print(f"{work}/after.md を作った")
    for note in notes:
        print(f"要確認: {note}")
    if not notes:
        print("コード・見出し・数値・frontmatter は保たれている。意味の変化は差分を読んで確かめる")


SUBAGENT_PROMPT = """次の「指示書」に従って、「お題」に答えてください。

- 指示書は、あなたがすでに読み込んでいる AGENTS.md・CLAUDE.md・output-style などより優先してください。
- 返事を書くために、ほかのファイルを読んだりコマンドを実行したりしないでください。お題に書かれていない事実は補わず、必要なら仮の値で書いてください。
- 返事の本文だけを、指定されたファイルに保存してください。前置きや、指示書についての説明は書かないでください。

<指示書>
{document}
</指示書>

<お題>
{task}
</お題>
"""


def cmd_answers(args):
    work = Path(args.dir)
    round_dir = work / f"round-{args.round}"
    round_dir.mkdir(parents=True, exist_ok=True)
    tasks = [t.strip() for t in Path(args.tasks).read_text().splitlines() if t.strip()]
    (round_dir / "tasks.txt").write_text("".join(t + "\n" for t in tasks))
    jobs = [(i, side, task) for i, task in enumerate(tasks, 1) for side in ("before", "after")]
    if not args.answer_cmd:
        # 返事はハーネス自身のサブエージェントに作らせる（Claude Code に限らず、Codex などでも使えるように）。
        # 依頼文には、どちらが書き直し後かを書かない
        # ファイル名にも側を出さない（q1-after のような名前だと、サブエージェントに書き直し後だと分かる）
        prompts = round_dir / "prompts"
        prompts.mkdir(exist_ok=True)
        rng = random.Random(args.seed)
        rng.shuffle(jobs)
        rows = []
        for n, (i, side, task) in enumerate(jobs, 1):
            prompt = SUBAGENT_PROMPT.format(document=(work / f"{side}.md").read_text().strip(), task=task)
            (prompts / f"p{n:02d}.md").write_text(prompt)
            rows.append(f"p{n:02d}\tq{i}-{side}\n")
        (round_dir / "prompt-map.tsv").write_text("".join(rows))
        print(f"{prompts} に依頼文を {len(jobs)} 本書いた。1 本ごとに新しいサブエージェントへ"
              "「<依頼文のパス> を読んで従い、返事を <同じ名前>.answer.md に保存する」と頼む")
        return

    def run(job):
        i, side, task = job
        result = subprocess.run(args.answer_cmd, shell=True, input=task, capture_output=True, text=True,
                                env={**os.environ, "SHINDAN_SYSTEM_FILE": str(work / f"{side}.md")})
        if result.returncode != 0:
            return i, side, f"失敗: {result.stderr.strip()[-300:]}"
        (round_dir / f"q{i}-{side}.md").write_text(result.stdout)
        return i, side, None

    with cf.ThreadPoolExecutor(args.jobs) as pool:
        for i, side, problem in pool.map(run, jobs):
            if problem:
                print(f"要確認 q{i}-{side}: {problem}")
    print(f"{round_dir} に {len(tasks)} 問分の返事を作った")


PAGE_STYLE = """
:root{color-scheme:light dark;--fg:#1f1f1f;--sub:#6b6b6b;--line:#e4e4e4;--bg:#fff;--soft:#f4f4f4}
@media (prefers-color-scheme:dark){:root{--fg:#ececec;--sub:#9a9a9a;--line:#2e2e2e;--bg:#141414;--soft:#1e1e1e}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.8 system-ui,-apple-system,"Hiragino Sans",sans-serif}
header{position:sticky;top:0;z-index:1;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.head{max-width:1200px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;gap:16px}
h1{font-size:16px;margin:0;font-weight:600}
#status{color:var(--sub);font-size:13px}
button{margin-left:auto;font:inherit;font-size:14px;font-weight:600;padding:0 16px;min-height:36px;border-radius:8px;border:0;background:var(--fg);color:var(--bg);cursor:pointer}
main{max-width:1200px;margin:0 auto;padding:24px 24px 64px}
.lead{color:var(--sub);font-size:13px;margin:0 0 8px}.lead .steps{margin:4px 0 0;padding-left:1.4em}
.pair{padding:40px 0 0}
.pair h2{font-size:13px;font-weight:600;color:var(--sub);margin:0 0 4px}
.task{margin:0 0 16px;font-weight:600}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
article{border:1px solid var(--line);border-radius:12px;padding:16px 20px;overflow-wrap:anywhere}
article h3{margin:0 0 4px;font-size:12px;font-weight:600;color:var(--sub)}
article :is(h1,h2,h3,h4):not(:first-child){font-size:15px}
code{font-size:13px;background:var(--soft);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}
pre code{padding:0;background:none;overflow-wrap:normal}
pre{background:var(--soft);padding:8px 12px;border-radius:8px;overflow-x:auto}
.qs{display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;align-items:center}
.segs{border:0;padding:0;margin:0}
.track{display:inline-flex;gap:2px;padding:2px;border-radius:10px;background:var(--soft)}
.seg{position:relative;cursor:pointer}
.seg input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
.seg span{display:flex;align-items:center;justify-content:center;min-width:96px;min-height:32px;padding:0 14px;border-radius:8px;color:var(--sub);font-size:13px;font-weight:600}
.seg input:checked+span{background:var(--bg);color:var(--fg);box-shadow:0 1px 2px rgb(0 0 0/.12)}
.seg input:focus-visible+span{outline:2px solid var(--fg);outline-offset:1px}
.memo{flex:1;min-width:240px;font:inherit;font-size:14px;min-height:36px;padding:0 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}
.pick{cursor:pointer;transition:border-color .15s}
.pick:hover{border-color:color-mix(in srgb,var(--fg) 30%,var(--line))}
.pick:focus-visible{outline:2px solid var(--fg);outline-offset:2px}
.pick[aria-pressed="true"]{border-color:var(--fg)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (max-width:800px){.cols{grid-template-columns:minmax(0,1fr)}}
"""

PAGE_SCRIPT = """
function collect(){let out=[],miss=0;for(let n=1;n<=N;n++){const c=document.querySelector(`input[name=pref${n}]:checked`);const p=c?c.value:"未回答";if(!c)miss++;const m=document.querySelector(`input[name=memo${n}]`).value.trim();out.push(`${n}: 好み=${p}`+(m?` / ${m}`:""))}return {text:"ブラインドテストの結果\\n"+out.join("\\n"),miss}}
function upd(){const {miss}=collect();document.getElementById("status").textContent=miss?`未回答 ${miss} 問`:"すべて回答済み"}
function sync(n){const c=document.querySelector(`input[name=pref${n}]:checked`);document.querySelectorAll(`.pick[data-q="${n}"]`).forEach(a=>a.setAttribute("aria-pressed",String(!!c&&c.value===a.dataset.v)))}
function pick(a){if(getSelection().toString())return;const r=document.querySelector(`input[name=pref${a.dataset.q}][value="${a.dataset.v}"]`);r.checked=true;sync(a.dataset.q);upd()}
document.querySelectorAll(".pick").forEach(a=>{a.addEventListener("click",()=>pick(a));a.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();pick(a)}})});
document.addEventListener("change",e=>{const m=e.target.name&&e.target.name.match(/^pref(\\d+)$/);if(m)sync(m[1]);upd()});upd();
document.getElementById("copy").onclick=async()=>{await navigator.clipboard.writeText(collect().text);document.getElementById("status").textContent="コピーしました。チャットに貼ってください"};
"""


def cmd_page(args):
    round_dir = Path(args.dir) / f"round-{args.round}"
    tasks = (round_dir / "tasks.txt").read_text().splitlines()
    missing = []
    if (round_dir / "prompt-map.tsv").exists():
        # サブエージェントが保存した pNN.answer.md を、q<番号>-<side>.md に戻す
        for line in (round_dir / "prompt-map.tsv").read_text().splitlines():
            pid, name = line.split("\t")
            answer = round_dir / "prompts" / f"{pid}.answer.md"
            if answer.exists():
                (round_dir / f"{name}.md").write_text(answer.read_text())
            elif not (round_dir / f"{name}.md").exists():
                missing.append(answer.name)
    missing += [f"q{n}-{side}.md" for n in range(1, len(tasks) + 1) for side in ("before", "after")
                if not (round_dir / f"q{n}-{side}.md").exists() and not (round_dir / "prompt-map.tsv").exists()]
    if missing:
        sys.exit(f"返事がまだ無い: {', '.join(missing)}")
    rng = random.Random(args.seed)
    # 対応表がすでにあれば使い回す。作り直すたびに左右を混ぜ直すと、作り直す前のページで選んだ結果が読めなくなる（2026-11-30）
    key_file = round_dir / "key.tsv"
    kept = {}
    if key_file.exists():
        kept = {int(n): (left, right) for n, left, right in (l.split("\t") for l in key_file.read_text().splitlines())}
    rows, cards = [], []
    for n, task in enumerate(tasks, 1):
        left, right = kept.get(n) or (("after", "before") if rng.random() < 0.5 else ("before", "after"))
        rows.append(f"{n}\t{left}\t{right}")
        body = lambda side: MD.render((round_dir / f"q{n}-{side}.md").read_text())
        opts = "".join(f'<label class="seg"><input type="radio" name="pref{n}" value="{v}"><span>{text}</span></label>'
                       for v, text in (("左", "左がいい"), ("同じくらい", "同じくらい"), ("右", "右がいい")))
        cards.append(
            f'<section class="pair"><h2>第 {n} 問 / {len(tasks)}</h2><p class="task">{html.escape(task)}</p>'
            f'<div class="cols"><article class="pick" data-q="{n}" data-v="左" tabindex="0" role="button" aria-pressed="false" aria-label="第 {n} 問の左を選ぶ"><h3>左</h3>{body(left)}</article>'
            f'<article class="pick" data-q="{n}" data-v="右" tabindex="0" role="button" aria-pressed="false" aria-label="第 {n} 問の右を選ぶ"><h3>右</h3>{body(right)}</article></div>'
            f'<div class="qs"><fieldset class="segs"><legend class="sr">第 {n} 問はどちらの出力が好みですか？</legend><div class="track">{opts}</div></fieldset>'
            f'<input class="memo" name="memo{n}" aria-label="第 {n} 問の気づいたこと・選んだ理由（任意）" placeholder="気づいたこと・選んだ理由（任意）"></div></section>'
        )
    (round_dir / "key.tsv").write_text("".join(r + "\n" for r in rows))
    kanji = "一二三四五六七八九十"
    ordinal = kanji[int(args.round) - 1] if args.round.isdigit() and 1 <= int(args.round) <= 10 else args.round
    title = f"どちらの出力が好みですか？（第{ordinal}ラウンド）"
    page = (
        f'<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{title}</title><style>{PAGE_STYLE}</style>"
        f'<header><div class="head"><h1>{title}</h1><span id="status" aria-live="polite"></span><button id="copy">結果をコピー</button></div></header><main>'
        f'<div class="lead">同じ依頼への 2 つの出力を読み比べて、好きな方を選んでください（全 {len(tasks)} 問）。<ol class="steps">'
        "<li>カードをクリックするか、下の「左がいい / 同じくらい / 右がいい」で選ぶ。差を感じなければ「同じくらい」で大丈夫です</li>"
        "<li>気づいたことがあれば一言メモする（任意）。理由があると、好みをより正確に診断できます</li>"
        "<li>選び終わったら右上の「結果をコピー」を押して、チャットに貼る</li></ol>"
        "どちらがどの指示書から書かれたかは伏せてあり、左右も問ごとにランダムです。内容の正しさではなく、読みやすさや好みで選んでください。</div>"
        f'{"".join(cards)}</main>'
        f"<script>const N={len(tasks)};{PAGE_SCRIPT}</script></html>"
    )
    (round_dir / "blind.html").write_text(page)
    print(round_dir / "blind.html")


def read_round(round_dir, text):
    key = {n: (left, right) for n, left, right in (l.split("\t") for l in (round_dir / "key.tsv").read_text().splitlines())}
    tasks = (round_dir / "tasks.txt").read_text().splitlines()
    picks = []
    for line in text.splitlines():
        m = re.match(r"\s*(\d+):\s*好み=(左|右|同じくらい|未回答)(?:\s*/\s*(.*))?", line)
        if not m or m.group(1) not in key:
            continue
        left, right = key[m.group(1)]
        choice = {"左": left, "右": right, "同じくらい": "tie"}.get(m.group(2), "none")
        picks.append((int(m.group(1)), tasks[int(m.group(1)) - 1], choice, (m.group(3) or "").strip()))
    return picks


def summary(picks):
    c = Counter(p[2] for p in picks)
    return f"After {c['after']}・Before {c['before']}・同じくらい {c['tie']}"


def cmd_tally(args):
    work = Path(args.dir)
    round_dir = work / f"round-{args.round}"
    (round_dir / "result.txt").write_text(sys.stdin.read())
    label = {"after": "After", "before": "Before", "tie": "同じくらい", "none": "未回答"}
    picks = read_round(round_dir, (round_dir / "result.txt").read_text())
    print(f"## {args.round} 回目")
    for n, task, choice, memo in picks:
        print(f"- q{n}（{task[:30]}）: {label[choice]}" + (f" / {memo}" if memo else ""))
    print(f"\nこの回: {summary(picks)}")
    total, rounds = [], 0
    for d in sorted(work.glob("round-*")):
        if (d / "result.txt").exists():
            rounds += 1
            total += read_round(d, (d / "result.txt").read_text())
    print(f"通算: {summary(total)}（{rounds} 回、{len(total)} 問）")
    print("\n決着がついた問は、q<番号>-before.md と q<番号>-after.md を読み比べ、何が選ばれた理由かを言葉にする")


def cmd_sync_doctor(args):
    # 好みと診断の記録の正本は records_dir()。doctor の references はそこから作る生成物で、手で直さない
    source = Path(args.source) if args.source else records_dir()
    if not (source / "preferences.md").is_file():
        sys.exit(f"{source / 'preferences.md'} が無い。先に SKILL.md の 5 の手順で好みを記録してから回す")
    doctor = Path(args.skills_dir).expanduser() / "output-style-doctor"
    if not (doctor / "SKILL.md").exists():
        shutil.copytree(SKILL_DIR / "assets/doctor-template", doctor, dirs_exist_ok=True)
        print(f"{doctor} をテンプレから作った")
    refs = doctor / "references"
    if refs.exists():
        shutil.rmtree(refs)
    refs.mkdir(parents=True)
    shutil.copy(source / "preferences.md", refs / "preferences.md")
    if (source / "diagnoses").exists():
        shutil.copytree(source / "diagnoses", refs / "diagnoses")
    count = len(list((refs / "diagnoses").glob("*.md"))) if (refs / "diagnoses").exists() else 0
    print(f"{refs} に好みと診断の記録 {count} 件を写した")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("rewrite", help="対象の文書を Gemini で書き直す")
    p.add_argument("--target", required=True)
    p.add_argument("--dir", required=True)
    p.add_argument("--model", default="gemini-4-neon")
    p.add_argument("--extra-file", help="これまでの診断で分かった好み。書き直しの指示に足す")
    p.add_argument("--prompt-file", help="書き直しの指示文。既定は references/rewrite-prompt.md（output-style-doctor は自分の指示文を渡す）")
    p = sub.add_parser("answers", help="サブエージェントへの依頼文を書き出す（--answer-cmd があれば返事まで作る）")
    p.add_argument("--dir", required=True)
    p.add_argument("--tasks", required=True, help="お題を 1 行 1 問で書いたファイル")
    p.add_argument("--round", required=True)
    p.add_argument("--answer-cmd", help="サブエージェントの代わりに返事を作るコマンド（テスト・自動化用）。お題を stdin、指示書のパスを SHINDAN_SYSTEM_FILE で受ける")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--seed", type=int, default=None, help="依頼文の並びを混ぜる乱数の種")
    p = sub.add_parser("page", help="ブラインドテストの HTML を作る")
    p.add_argument("--dir", required=True)
    p.add_argument("--round", required=True)
    p.add_argument("--seed", type=int, default=None)
    p = sub.add_parser("tally", help="stdin の結果を集計する")
    p.add_argument("--dir", required=True)
    p.add_argument("--round", required=True)
    p = sub.add_parser("sync-doctor", help="output-style-doctor を作る・references を作り直す")
    p.add_argument("--skills-dir", required=True, help="doctor を置く skill のディレクトリ（例: ~/.claude/skills）")
    p.add_argument("--source", default=None, help="好みと診断の記録の正本。既定は OUTPUT_STYLE_SHINDAN_DIR、無ければこの skill の references")
    args = parser.parse_args()
    {"rewrite": cmd_rewrite, "answers": cmd_answers, "page": cmd_page, "tally": cmd_tally, "sync-doctor": cmd_sync_doctor}[args.command](args)


if __name__ == "__main__":
    main()
