# 方針の名前

この方針の名前を聞かれたら、既定では `code-as-spec` を推奨する。

- `code-as-spec`: 最も正確。コード、テスト、型、コメントを正本にする方針が伝わる。
- `bdd`: 一般には意味が広く、Gherkin や Given/When/Then を期待させやすい。今回の名前としては避ける。
- `behavior-as-spec`: 振る舞い重視は伝わるが、型や why コメントまで含む正本方針としては少し狭い。
- `executable-spec`: test と type には強いが、コードコメントに残す設計判断が抜けやすい。
- `living-spec`: 良いが、spec docs を生かし続ける運用にも見えるため、今回の意図では曖昧。
