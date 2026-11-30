#!/usr/bin/env python3
"""git の操作をセッションごとに記録して判定する。

- ブランチ作成の実績を記録し、ブランチ・stash・worktree の後片付けの許可を判定する。
- 作業ツリーの HEAD の取り合いを止める。セッションが最後に見た HEAD と今の HEAD が違うとき、
  HEAD を動かす・HEAD に積むコマンド（commit・merge・reset など）を拒む。同じ作業ツリーを別のセッションが
  切り替えると、自分のブランチに commit したつもりで別のブランチに載るため。
"""

import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, timeout=5)
    return result.stdout.strip() if result.returncode == 0 else ""


def literal(value):
    return bool(value) and not any(c in value for c in "$`*?[]{}\n")


def directory(value, cwd):
    if not literal(value):
        return None
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (cwd / path).resolve()


HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
SHELL_READER = re.compile(r"(^|[\s;&|(])(ba|z|da)?sh(\s[^;&|]*)?<<")


def without_heredoc_bodies(command):
    """commit メッセージなどの heredoc 本文をコマンドとして読まない。シェルが受ける本文は実行されるので残す。"""
    lines, kept, end = command.split("\n"), [], None
    for line in lines:
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        kept.append(line)
        match = HEREDOC.search(line)
        if match and not SHELL_READER.search(line):
            end = match.group(2)
    return "\n".join(kept)


# 2>&1・>/dev/null・< file などのリダイレクト。& を区切りと読むと 2> がブランチの名前に混ざり、
# 消せるブランチまで止めていた（2026-11-30 retro）。コマンドを読む前に取り除く。
REDIRECT = re.compile(r"(?<!\S)\d*(?:>>|>|<)(?:&\d+|\s*[^\s;&|]+)")


def commands(command, cwd):
    command = REDIRECT.sub(" ", without_heredoc_bodies(command))
    lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    segment = []
    for token in [*lexer, ";"]:
        if token and all(c in ";&|\n" for c in token):
            if segment:
                while segment and segment[0] in {"do", "then", "else", "command"}:
                    segment = segment[1:]
                if not segment:
                    continue
                if segment[0] == "cd" and len(segment) == 2:
                    cwd = directory(segment[1], cwd) if cwd else None
                else:
                    yield cwd, segment
            segment = []
        else:
            segment.append(token)


def git_command(cwd, argv):
    if not argv or Path(argv[0]).name != "git":
        return None, []
    args = argv[1:]
    while args and args[0].startswith("-"):
        option = args[0]
        if option == "-C" and len(args) > 1:
            cwd = directory(args[1], cwd) if cwd else None
            args = args[2:]
        elif option in {"--no-pager", "--no-optional-locks"}:
            args = args[1:]
        else:
            # git-dir/config の変更は解釈せず、削除なら判定不能として拒む。
            cwd = None
            args = args[2:] if option in {"-c", "--git-dir", "--work-tree"} else args[1:]
    return cwd, args


def branch_operation(args):
    if not args:
        return None, []
    if args[0] == "branch":
        flags = [arg for arg in args[1:] if arg.startswith("-") and arg != "--"]
        names = [arg for arg in args[1:] if not arg.startswith("-")]
        if any(arg == "--delete" or (arg.startswith("-") and not arg.startswith("--")
                                     and any(c in arg[1:] for c in "dD")) for arg in flags):
            return "delete", names
        if not flags and names:
            return "create", names[:1]
    flag = {"switch": "-c", "checkout": "-b", "worktree": "-b"}.get(args[0])
    if flag and flag in args:
        index = args.index(flag) + 1
        if index < len(args):
            return "create", [args[index]]
    return None, []


def common_dir(repo):
    value = git(repo, "rev-parse", "--git-common-dir")
    return directory(value, repo) if value else None


def branch_identity(repo, name):
    if not literal(name) or name.startswith("-"):
        return None
    common = common_dir(repo)
    if not common or not git(repo, "rev-parse", "--verify", "refs/heads/" + name):
        return None
    log = common / "logs" / "refs" / "heads" / name
    if not log.is_file():
        return None
    # 追記されても変わらない作成記録と inode を使い、同名の再作成には許可を継承しない。
    with log.open("rb") as stream:
        first = stream.readline()
    return [str(common), name, log.stat().st_ino, first.decode(errors="replace")]


def key(value):
    return hashlib.sha256(value.encode()).hexdigest()


def state_dir(payload):
    session = payload.get("session_id")
    if not session:
        return None
    root = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state")))
    return root / "agent-cleanup" / key(session)


def read_state(path):
    return json.loads(path.read_text()) if path and path.is_file() else None


def write_state(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value))
    temporary.replace(path)


def owned_path(state, repo, name):
    common = common_dir(repo)
    return state / ("branch-" + key(str(common) + "\0" + name) + ".json") if state and common else None


def branch_allowed(state, repo, name):
    if not literal(name) or name.startswith("-"):
        return False
    identity = branch_identity(repo, name)
    if identity and read_state(owned_path(state, repo, name)) == identity:
        return True
    sha = git(repo, "rev-parse", "--verify", "refs/heads/" + name)
    if not sha:
        return False
    if git(repo, "for-each-ref", "--count=1", "--contains", sha, "refs/remotes"):
        return True
    return any(name != base and subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", sha, "refs/heads/" + base],
        capture_output=True, timeout=5).returncode == 0 for base in ("main", "master")) \
        or squash_merged(repo, name, sha)


def _patch_id(repo, *diff_args):
    diff = subprocess.run(["git", "-C", str(repo), "diff", *diff_args], capture_output=True, timeout=10)
    if diff.returncode != 0 or not diff.stdout:
        return ""
    done = subprocess.run(["git", "-C", str(repo), "patch-id", "--stable"], input=diff.stdout,
                          capture_output=True, timeout=10)
    return done.stdout.decode().split(" ", 1)[0] if done.returncode == 0 else ""


def squash_merged(repo, name, sha):
    """ブランチの変更が、既定ブランチに取り込み済みかを手元だけで判定する。
    squash でマージするとブランチは main の祖先にならず、マージ後にリモートのブランチも消えるので、
    祖先かどうかでは分からない（公開 repo は squash が既定。2026-11-30 retro）。
    gh で PR を引くと、フックの環境ではプロキシが渡らず GitHub に届かないので、通信は使わない。次のどちらかで取り込み済みとみなす。
    - main にマージしても main の tree が変わらない（merge commit で入ったもの、など）
    - 分岐点からブランチの先までの変更全体と同じ patch-id の commit が、分岐点より後の main にある（squash の commit）"""
    for base in ("main", "master"):
        ref = "refs/heads/" + base
        if name == base or not git(repo, "rev-parse", "--verify", "-q", ref):
            continue
        fork = git(repo, "merge-base", ref, sha)
        want = fork and _patch_id(repo, fork, sha)
        if not want:
            # 中身の変更が無いブランチ（空の commit だけ）は、ほかのセッションが作ったばかりの作業ブランチかもしれないので数えない
            continue
        merged = git(repo, "merge-tree", "--write-tree", ref, sha)
        if merged and merged.splitlines()[0] == git(repo, "rev-parse", ref + "^{tree}"):
            return True
        for commit in git(repo, "rev-list", "--no-merges", "--max-count=500", f"{fork}..{ref}").split():
            if _patch_id(repo, commit + "^", commit) == want:
                return True
    return False


def worktree_target(repo, value):
    target = directory(value, repo)
    if not target or ".." in Path(value).parts or target.is_symlink():
        return False
    parts = target.parts
    if any(parts[i:i + 2] == (".claude", "worktrees") for i in range(len(parts) - 2)):
        return True
    # 名前に依存せず git に登録された worktree も対象にする。主作業ツリーは含めない。
    roots = [line[9:] for line in git(repo, "worktree", "list", "--porcelain").splitlines()
             if line.startswith("worktree ")]
    return any(target == Path(root).resolve() for root in roots[1:])


def stash_drop_allowed(repo, args):
    """drop する stash の変更がすべて HEAD に入っていて、消しても git から戻せるときだけ True。"""
    refs = [arg for arg in args[2:] if arg not in {"-q", "--quiet"}]
    if len(refs) > 1:
        return False
    ref = refs[0] if refs else "stash@{0}"
    if ref.isdigit():
        ref = "stash@{" + ref + "}"
    # 番号は別セッションの stash push でずれるので、実在しない・組み立てた参照は判定しない。
    if not (ref.startswith("stash@{") and ref.endswith("}") and ref[7:-1].isdigit()):
        return False
    if not git(repo, "rev-parse", "--verify", "--quiet", ref + "^{commit}"):
        return False
    # -u / -a の stash は未追跡ファイルを第 3 親に持ち、HEAD に控えが無い。
    if git(repo, "rev-parse", "--verify", "--quiet", ref + "^3"):
        return False
    paths = git(repo, "diff", "--name-only", "-z", ref + "^1", ref).split("\0")
    paths = [path for path in paths if path]
    if not paths:
        return True
    # 作業ツリーの最終状態だけを見る。stage 途中の状態 (第 2 親) は控えの対象にしない。
    result = subprocess.run(["git", "-C", str(repo), "diff", "--quiet", ref, "HEAD", "--", *paths],
                            capture_output=True, timeout=5,
                            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_LITERAL_PATHSPECS": "1"})
    return result.returncode == 0


# HEAD に積む・HEAD を動かすコマンド。HEAD の不一致のときに止める。
HEAD_WRITERS = {"commit", "merge", "rebase", "reset", "cherry-pick", "revert", "pull", "am", "stash"}


def head_kind(git_repo, args):
    """switch: 明示のブランチの切り替え（HEAD を受け入れ直す）。write: 不一致なら止める。read: それ以外。"""
    if not args:
        return "read"
    name, rest = args[0], args[1:]
    if name == "switch":
        return "switch"
    if name == "checkout":
        if "--" in rest:
            return "read"
        if any(arg in {"-b", "-B", "--detach"} for arg in rest):
            return "switch"
        positional = [arg for arg in rest if not arg.startswith("-")]
        # ファイルの取り出し（git checkout f.txt）は HEAD を受け入れ直す操作にしない。
        if len(positional) == 1 and git(git_repo, "rev-parse", "--verify", "--quiet", positional[0] + "^{commit}"):
            return "switch"
        return "read"
    if name == "stash" and rest[:1] in (["list"], ["show"]):
        return "read"
    return "write" if name in HEAD_WRITERS else "read"


def worktree_head(git_repo):
    """作業ツリーと、その HEAD（ブランチなら refs/heads/<name>、detached なら commit）。"""
    top = git(git_repo, "rev-parse", "--show-toplevel")
    if not top:
        return None, None
    return top, git(git_repo, "symbolic-ref", "-q", "HEAD") or git(git_repo, "rev-parse", "--verify", "--quiet", "HEAD")


def head_path(state, top):
    return state / ("head-" + key(top) + ".json")


def short_head(value):
    return value.removeprefix("refs/heads/") if value.startswith("refs/") else value[:12]


def head_git_command(cwd, argv):
    """HEAD の判定用。-c の設定は作業ツリーを変えないので読み飛ばす（git_command は削除の判定のため捨てる）。"""
    if not argv or Path(argv[0]).name != "git":
        return None, []
    args = list(argv[1:])
    while len(args) > 1 and args[0] == "-c":
        args = args[2:]
    return git_command(cwd, ["git", *args])


def head_guard(payload, state, parsed, event):
    """HEAD の不一致を調べる。止めるなら deny の応答、そうでなければ None。Post では見た HEAD を記録する。"""
    switched = set()
    for repo, argv in parsed:
        git_repo, args = head_git_command(repo, argv)
        if not git_repo or not args:
            continue
        top, current = worktree_head(git_repo)
        if not top or not current:
            continue
        kind = head_kind(git_repo, args)
        record = head_path(state, top)
        seen = (read_state(record) or {}).get("head")
        if event == "PreToolUse":
            if kind == "switch":
                switched.add(top)
            elif kind == "write" and top not in switched and seen and seen != current:
                return {"hookSpecificOutput": {"hookEventName": event, "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"作業ツリー {top} の HEAD が、このセッションが最後に見た {short_head(seen)} から "
                            f"{short_head(current)} に変わっています。別のセッションか手で切り替えられた可能性があります。"
                            "別のセッションが使っているなら、git worktree add で作業ツリーを分けてそちらで続けてください。"
                            f"今の HEAD のまま続けてよいと確かめたなら、git switch {short_head(current)} を明示してから実行してください。")}}
        elif event == "PostToolUse" and (kind != "read" or not seen):
            # 読むだけのコマンドでは上書きしない（不一致のあとの git status で素通りさせない）。
            write_state(record, {"head": current})
    return None


def evaluate(payload):
    if payload.get("tool_name") != "Bash":
        return {}
    command = payload.get("tool_input", {}).get("command", "")
    if not any(word in command for word in ("git", "rm")):
        return {}
    event = payload.get("hook_event_name", "PreToolUse")
    state = state_dir(payload)
    cwd = Path(payload.get("cwd") or os.getcwd())
    parsed = list(commands(command, cwd))
    if state and event in {"PreToolUse", "PostToolUse"}:
        try:
            denial = head_guard(payload, state, parsed, event)
        except (ValueError, OSError, subprocess.TimeoutExpired):
            # 取り合いの判定に失敗しても、git clone などの通常の操作は止めない。
            denial = None
        if denial:
            return denial
    creations = []
    approved = bool(parsed)
    for repo, argv in parsed:
        git_repo, args = git_command(repo, argv)
        operation, names = branch_operation(args)
        if operation == "delete":
            if not git_repo or not names or not all(branch_allowed(state, git_repo, name) for name in names):
                if event == "PreToolUse":
                    return {"hookSpecificOutput": {"hookEventName": event, "permissionDecision": "deny",
                            "permissionDecisionReason": "このセッションで作成した記録も、push・取り込み済みの記録もないブランチは削除できません。"}}
                approved = False
        elif args[:2] == ["stash", "drop"]:
            if not git_repo or not stash_drop_allowed(git_repo, args):
                if event == "PreToolUse":
                    return {"hookSpecificOutput": {"hookEventName": event, "permissionDecision": "deny",
                            "permissionDecisionReason": "drop する stash の変更が HEAD に入っておらず、消すと git から戻せません（未追跡ファイルを含む stash、存在しない・組み立てた参照も含む）。不要か確かめたうえで、ユーザーに手で消してもらってください。"}}
                approved = False
        elif operation == "create" and git_repo:
            creations.extend((str(git_repo), name) for name in names if literal(name))
            approved = False
        elif argv[0] == "rm" and repo:
            targets = [arg for arg in argv[1:] if not arg.startswith("-")]
            approved = approved and bool(targets) and all(worktree_target(repo, name) for name in targets)
        elif args[:2] == ["worktree", "remove"] and git_repo:
            targets = [arg for arg in args[2:] if not arg.startswith("-")]
            approved = approved and len(targets) == 1 and worktree_target(git_repo, targets[0])
        else:
            approved = False
    if event == "PermissionRequest":
        return {"hookSpecificOutput": {"hookEventName": event, "decision": {"behavior": "allow"}}} if approved else {}
    if state and creations and payload.get("tool_use_id"):
        pending = state / ("tool-" + key(payload["tool_use_id"]) + ".json")
        if event == "PreToolUse":
            write_state(pending, [[repo, name] for repo, name in creations
                                  if not git(repo, "rev-parse", "--verify", "refs/heads/" + name)])
        elif event == "PostToolUse":
            result = payload.get("tool_response", {})
            failed = isinstance(result, dict) and (result.get("exit_code", 0) != 0
                       or result.get("interrupted") or result.get("is_error")
                       or "fatal:" in (result.get("stderr") or ""))
            if not failed:
                for repo, name in read_state(pending) or []:
                    identity = branch_identity(Path(repo), name)
                    if identity:
                        write_state(owned_path(state, Path(repo), name), identity)
            pending.unlink(missing_ok=True)
    return {}


if __name__ == "__main__":
    payload = {}
    try:
        payload = json.load(sys.stdin)
        response = evaluate(payload)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        # 判定不能を許可扱いにしない。通常コマンドは冒頭で対象外になる。
        reason = "後片付けの許可判定に失敗しました: " + str(error)
        if payload.get("hook_event_name") == "PermissionRequest":
            response = {"hookSpecificOutput": {"hookEventName": "PermissionRequest",
                        "decision": {"behavior": "deny", "message": reason}}}
        else:
            response = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                        "permissionDecisionReason": reason}}
    if response:
        print(json.dumps(response, ensure_ascii=False))
