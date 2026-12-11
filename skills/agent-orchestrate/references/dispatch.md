# 投函の前後の確認(詳細)

SKILL.md の Workflow 2 の末尾と Workflow 4 の詳細。投函の前後の確認(dispatch_task.sh)、初回起動の信頼ダイアログ、
バックグラウンドの完了通知を持つ。送ること自体は tmux-messenger skill が正本。
`<skill-dir>` は、この skill(SKILL.md のあるディレクトリ)の絶対パスを指す。

## 投函の前後の確認はスクリプトが行う

`bash <skill-dir>/scripts/dispatch_task.sh <worker-pane> '<1 行のメッセージ>'` で投函する。終了コードのとおりに扱い、0 以外で「worker に任せた」と報告しない。

- tmux では、起動中の表示(`loading`・`Initializing`・`MCP startup`)が消えて入力欄(`›`・`Ctx:`・`Ask anything`・`(auto)`)が出るまで待ってから送る。
  起動バナーの間に送ると本文が丸ごと飲まれるため。`ensure_worker_pane.sh` の準備完了の確認だけでは足りない(1 回の capture では、出たばかりのバナーを見逃す)。
- 送ったあと、実行中の表示(`Working`・`esc to interrupt`)が出るのを待つ。出なければ 1 回だけ立て直す。画面に本文が残っていれば Enter だけを、
  消えていれば本文を送り直す(入力欄に本文が残っているのに本文を送ると、同じ task を二重に投函する)。
- Herdr では tmux-messenger の `herdr_send.sh` に任せる。着弾と、`idle` だった agent が `working` に変わったことを確かめ、Enter だけを 1 回送り直す。
- 終了コード 1 は投函を確かめられなかったこと、3 は信頼の確認ダイアログが出ていること(下の節のとおり答えてから投函し直す)。
  入力欄や実行中の表示が agent の更新で変わったら、`AGENT_ORCHESTRATE_PROMPT_RE`・`AGENT_ORCHESTRATE_RUNNING_RE` で差し替えてから、スクリプトの既定値を直す。

## 初回起動の信頼ダイアログ

- **その repo で初めて起動したときは、信頼の確認ダイアログを片付けてから投函する**。準備完了マーカーはダイアログの間は出ないので、tmux でも Herdr でも待ちのタイムアウトに落ちる。
  tmux では `dispatch_task.sh` がダイアログ(claude のフォルダ、codex のディレクトリと hooks)を見つけると、送らずに終了コード 3 で止まる。
  止まったら下のとおり答えてから投函し直す。Herdr では `herdr pane read` で見てから投函する。
  - claude: 「フォルダを信頼するか」の 1 段。orchestrator が 1 回だけ `Enter`(既定で選ばれている「1. Yes, I trust this folder」)を送る。
  - codex: 「ディレクトリの信頼」と「hooks の信頼」の 2 段。`Enter` 1 回では 2 段目で止まったままになり、そこへ task を投函すると本文が丸ごと吸い込まれて、
    worker は何もせずに終わる。`›` プロンプトが出るまで確かめながら、**残っている段の数だけ**答える
    (同じ repo の codex をすでに起動していれば出ない。1 段目で `ensure_worker_pane.sh` の判定が通り、出会わないこともある)。

  これは初回起動の環境の確認で、task の実行中の設計の承認とは別物なので、同じ pane への 1 回きりの介入として扱ってよい。

## バックグラウンドの完了通知(追加で使ってよい経路)

- **追加で使ってよい経路**: ホストの CLI の Bash 相当のツールが、「バックグラウンドで実行した処理が終わると通知が届き、ターンが自動で再開する」ことを
  **ツール自身の説明文に明記している**場合に限り、投函と同じターンで
  `bash <skill-dir>/scripts/wait_for_report.sh --i-confirmed-run-in-background-auto-resumes-my-turn /tmp/<slug>-report.md`
  をその機能で起動しておける(例: Claude Code の Bash tool の `run_in_background: true`)。これで `report_file.done` が現れたことを、キー入力なしで知れる。
  - 通知には `worker完了検知: status=... summary=... delivery=... report=<path>` が入る。並行の投函や修正のラウンドが重なっていても、どの task の完了かは `report=` のパスで見分ける(推測で決めない)。
  - この機能があると確かめられないなら使わない。シェルの `&` では代わりにならず、通知は来ない(script が確認のフラグを必須にしているのはこのため)。
  - 使っても courier は省かない。並行の投函を混ぜないこと、この機能を持たないホストへの経路、配送の記録(receipt)は courier の役目のまま。
