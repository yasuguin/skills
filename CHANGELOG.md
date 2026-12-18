# yasuguin-skills

## 2.1.0

### Minor Changes

- [#50](https://github.com/yasuguin/skills/pull/50) [`296d1c9`](https://github.com/yasuguin/skills/commit/296d1c91f3ff6936d3d6ad61ee39bf45d487c9b0) Thanks [@yasuguin](https://github.com/yasuguin)! - test-human-walkthrough: run every step in the main conversation instead of handing steps 2–5 to a read-only subagent

### Patch Changes

- [#52](https://github.com/yasuguin/skills/pull/52) [`8de0323`](https://github.com/yasuguin/skills/commit/8de03238dd6083bcd6b74a57c56cd66bf2127518) Thanks [@yasuguin](https://github.com/yasuguin)! - ask-me: point to principle-ask-only-decisions for what to ask instead of restating it

## 2.0.0

### Major Changes

- [#39](https://github.com/yasuguin/skills/pull/39) [`1921f3b`](https://github.com/yasuguin/skills/commit/1921f3bfa8ad3815ea6601431ac7b43bf8d2f50f) Thanks [@yasuguin](https://github.com/yasuguin)! - skill-kaizen: replace it with kaizen, which also covers whole-session reviews and decides between checks, skills, always-loaded files, and tools

- [#16](https://github.com/yasuguin/skills/pull/16) [`b2e7388`](https://github.com/yasuguin/skills/commit/b2e73881012f411baacbc4c4fb6e15c2e592c72d) Thanks [@yasuguin](https://github.com/yasuguin)! - Rename pane-send to tmux-messenger

### Minor Changes

- [#13](https://github.com/yasuguin/skills/pull/13) [`f5c3c4e`](https://github.com/yasuguin/skills/commit/f5c3c4eb130adbcd5e40d3b109c83611910320e0) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: add dispatch_task.sh that waits for the worker to be ready and confirms the task started, retrying once

- [#41](https://github.com/yasuguin/skills/pull/41) [`4a23052`](https://github.com/yasuguin/skills/commit/4a23052ced84263445011d9d40270493829fbacf) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec and just-ask: maintain them in the export source; code-as-spec now leads to no-docs, no-comments, and no-prose, and just-ask answers how from code and why from history

- [#29](https://github.com/yasuguin/skills/pull/29) [`d1eb2fb`](https://github.com/yasuguin/skills/commit/d1eb2fb1b90e2e382a67be76e2299b73aa942533) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: keep comments only for external constraints, put own-code reasons in commit bodies, and treat ADRs as a last resort

- [#36](https://github.com/yasuguin/skills/pull/36) [`4389adf`](https://github.com/yasuguin/skills/commit/4389adfcc24510e53470e9ed253efaf45ede9ec4) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: narrow the skill to where each piece of information goes, and point to principle skills and `correct` for the rest; skill-kaizen: point to the single-source-of-truth principle

- [#46](https://github.com/yasuguin/skills/pull/46) [`ff21937`](https://github.com/yasuguin/skills/commit/ff219370786ef70d2810c7027cf9cb0e3911daa2) Thanks [@yasuguin](https://github.com/yasuguin)! - kaizen: absorb pstack correct to stop mistakes agents keep repeating in a repo

- [#42](https://github.com/yasuguin/skills/pull/42) [`c066a8f`](https://github.com/yasuguin/skills/commit/c066a8f49da939a38225b025c62c9e2b8365213e) Thanks [@yasuguin](https://github.com/yasuguin)! - feat: add no-docs and no-comments, and teach just-ask how and why

- [#40](https://github.com/yasuguin/skills/pull/40) [`915edc7`](https://github.com/yasuguin/skills/commit/915edc7ef1e2c2831fa263586c8dd44a4608dcd2) Thanks [@yasuguin](https://github.com/yasuguin)! - feat: add kaizen, which turns corrections and rework into lasting fixes

- [#37](https://github.com/yasuguin/skills/pull/37) [`dce364c`](https://github.com/yasuguin/skills/commit/dce364c862d76b7ff6d84fe2fd4b2de2763c0ab0) Thanks [@yasuguin](https://github.com/yasuguin)! - feat: add two principle skills and narrow agent-doctor to enforcement, speed, and cost

- [#45](https://github.com/yasuguin/skills/pull/45) [`962dcba`](https://github.com/yasuguin/skills/commit/962dcbab9ce4c1aec90d1063a1d0e6ef558f8e4c) Thanks [@yasuguin](https://github.com/yasuguin)! - watchless: add skill that summarizes a YouTube video into one HTML page

- [#20](https://github.com/yasuguin/skills/pull/20) [`45b49a4`](https://github.com/yasuguin/skills/commit/45b49a4972262e5a3f604c71f59741d61e3bcd97) Thanks [@yasuguin](https://github.com/yasuguin)! - Export skill updates: image-gen asks which generator to use and adds an SVG route, safety-guard handles squash-merged branches and git restore, output-style-shindan records dir, tmux-messenger rename in README

- [#44](https://github.com/yasuguin/skills/pull/44) [`c19fc61`](https://github.com/yasuguin/skills/commit/c19fc6106e1bf586001b8cade10b9546d01e7e8c) Thanks [@yasuguin](https://github.com/yasuguin)! - feat: add principle-ask-only-decisions and look once after layout changes

- [#17](https://github.com/yasuguin/skills/pull/17) [`346251f`](https://github.com/yasuguin/skills/commit/346251f5ade2f37c5a49c4c7e0a874d8b7e3a080) Thanks [@yasuguin](https://github.com/yasuguin)! - grill-visual: open screens with the bundled open.sh instead of a personal command, and keep sessions in the OS temp directory by default

- [#48](https://github.com/yasuguin/skills/pull/48) [`64785e4`](https://github.com/yasuguin/skills/commit/64785e444e926eaeb77993684f397b8151209d49) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: hand only implementation and sizeable investigation to workers, and stop before typing into the codex hooks-trust dialog

- [#34](https://github.com/yasuguin/skills/pull/34) [`2a2bef6`](https://github.com/yasuguin/skills/commit/2a2bef6f11a9df77e6e462db0e7ac914bb872055) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: enforce intent in the order structure, types, lint, tests; keep only code, tests, and types as the source of truth; fix structural candidates in a separate commit

### Patch Changes

- [#15](https://github.com/yasuguin/skills/pull/15) [`40f1c8f`](https://github.com/yasuguin/skills/commit/40f1c8f47f7fb6bd5eebaf0eb01a96bee1bba942) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: add close_worker_pane.sh so a worker pane that is still working (for example on a follow-up the user typed into it) is not closed after its report

- [#25](https://github.com/yasuguin/skills/pull/25) [`82e493c`](https://github.com/yasuguin/skills/commit/82e493c44e5a6c9656acd6f34defc4ee2d1d0926) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: keep each rule in one place and move route manifest internals to references

- [#22](https://github.com/yasuguin/skills/pull/22) [`7a61e6a`](https://github.com/yasuguin/skills/commit/7a61e6a665f0c662b754979902002b91b8eeeb39) Thanks [@yasuguin](https://github.com/yasuguin)! - cli-creator: keep the Python + uv rules in SKILL.md since Python is the default language

- [#21](https://github.com/yasuguin/skills/pull/21) [`cdfba04`](https://github.com/yasuguin/skills/commit/cdfba040fd8113e6996d7de94e2584d3218abb3b) Thanks [@yasuguin](https://github.com/yasuguin)! - cli-creator: move per-claim sources and the Python rules to references, and fold the review checklist into the workflow

- [#23](https://github.com/yasuguin/skills/pull/23) [`9ee0ad6`](https://github.com/yasuguin/skills/commit/9ee0ad659d02dd10eb657de7fa888a41c9efff8c) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: move the comment-sweep criteria and naming notes to references and remove repeated rules

- [#31](https://github.com/yasuguin/skills/pull/31) [`d21e298`](https://github.com/yasuguin/skills/commit/d21e2986c96a73d2aec0743a9972c96daac2d609) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: sort comments with a fresh-eye subagent and allow one retry per scope in comment-sweep

- [#47](https://github.com/yasuguin/skills/pull/47) [`1d24994`](https://github.com/yasuguin/skills/commit/1d2499408feccc7ac079e89616699238412463d6) Thanks [@yasuguin](https://github.com/yasuguin)! - Fix the tmux courier looking for tmux_send.sh in the wrong directory

- [#43](https://github.com/yasuguin/skills/pull/43) [`8eb001e`](https://github.com/yasuguin/skills/commit/8eb001e43a597fe0629b153b7a7ddb52971db1df) Thanks [@yasuguin](https://github.com/yasuguin)! - fix: restore what was lost when merging skills, found by an outside review

- [#26](https://github.com/yasuguin/skills/pull/26) [`308b8f8`](https://github.com/yasuguin/skills/commit/308b8f860b06700a66830e81c999d9d1412a263e) Thanks [@yasuguin](https://github.com/yasuguin)! - Slim exported skills: inline always-read gotchas, move gmn steps, setup and exit steps to references

- [#27](https://github.com/yasuguin/skills/pull/27) [`cedb51c`](https://github.com/yasuguin/skills/commit/cedb51c20e4bc6526a29f16d928c54123f7ce167) Thanks [@yasuguin](https://github.com/yasuguin)! - Keep gotchas in references/gotchas.md for agent-doctor and image-gen

- [#11](https://github.com/yasuguin/skills/pull/11) [`57101ac`](https://github.com/yasuguin/skills/commit/57101acb2f436bb3309bcb0b5594f2fec4ffaa34) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-doctor, image-gen: move gotchas to references/gotchas.md

- [#38](https://github.com/yasuguin/skills/pull/38) [`b257ca6`](https://github.com/yasuguin/skills/commit/b257ca6a3d3abcf357fa65b6c8f133ba121ea9fb) Thanks [@yasuguin](https://github.com/yasuguin)! - docs: restore how to read history outside functions and move reasons from PR reviews

- [#30](https://github.com/yasuguin/skills/pull/30) [`a4da5cf`](https://github.com/yasuguin/skills/commit/a4da5cfd8cb33cbacc0e9f31ef35d0c571719a83) Thanks [@yasuguin](https://github.com/yasuguin)! - grill-visual: keep start.sh session paths valid on macOS bash 3.2 when TMPDIR ends with a slash

- [#28](https://github.com/yasuguin/skills/pull/28) [`7b5c478`](https://github.com/yasuguin/skills/commit/7b5c478b3b456fe10f0e4ea2b9c08cb2d2587a2f) Thanks [@yasuguin](https://github.com/yasuguin)! - grill-visual, skill-kaizen: specify the Japanese writing style for screen questions and final reports

- [#33](https://github.com/yasuguin/skills/pull/33) [`bb7552f`](https://github.com/yasuguin/skills/commit/bb7552fb64c623c3708290a3c9db8a61def4ab66) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: require a reason, an expiry, and an approver on each lint suppression

- [#18](https://github.com/yasuguin/skills/pull/18) [`bffd827`](https://github.com/yasuguin/skills/commit/bffd827ad7d705806c52530d5732fe350a46be69) Thanks [@yasuguin](https://github.com/yasuguin)! - cli-creator: use the same machine-mode flag names in the checklist; skill-kaizen: drop an unused prerequisite

- [#19](https://github.com/yasuguin/skills/pull/19) [`7be01df`](https://github.com/yasuguin/skills/commit/7be01df2a42b32ec793c693be2e33ebdf45104c2) Thanks [@yasuguin](https://github.com/yasuguin)! - skill-kaizen: restore domain-modeling as a prerequisite (used in references/retro-mapping.md)

- [#24](https://github.com/yasuguin/skills/pull/24) [`65a1df5`](https://github.com/yasuguin/skills/commit/65a1df52d6976cba93c84a75cc9f6c01a7a9be1c) Thanks [@yasuguin](https://github.com/yasuguin)! - skill-kaizen: keep each rule in one place and move the eval format guide to references

- [#32](https://github.com/yasuguin/skills/pull/32) [`7ce6d2d`](https://github.com/yasuguin/skills/commit/7ce6d2d8ea4e84cdb2e2d80c0c23f1eea77e8f2b) Thanks [@yasuguin](https://github.com/yasuguin)! - skill-kaizen: write Python commands as `uv run --no-project <script.py>` / `-m <module>` instead of putting `python` after `uv run`

- [#35](https://github.com/yasuguin/skills/pull/35) [`7d2f782`](https://github.com/yasuguin/skills/commit/7d2f78216b628b1e1dd23ce73e2c7af7995ba768) Thanks [@yasuguin](https://github.com/yasuguin)! - code-as-spec: fix correctness-protecting suppressions in the structural-fix step instead of only reporting them

- [#14](https://github.com/yasuguin/skills/pull/14) [`203ab87`](https://github.com/yasuguin/skills/commit/203ab871e45ee4a7a6916bd71e3e911f51567658) Thanks [@yasuguin](https://github.com/yasuguin)! - Run the tmux tests in their own detached session instead of adding windows to the current one

## 1.1.0

### Minor Changes

- [#10](https://github.com/yasuguin/skills/pull/10) [`032208b`](https://github.com/yasuguin/skills/commit/032208b4ec16131b90cf5b267a4145cc68e59495) Thanks [@yasuguin](https://github.com/yasuguin)! - image-gen: allow automatic invocation

- [#5](https://github.com/yasuguin/skills/pull/5) [`9348f4d`](https://github.com/yasuguin/skills/commit/9348f4de5cafac4ddd911aa88867c221ccaa79df) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-doctor: put rule optimization first and add cost diagnosis

- [#9](https://github.com/yasuguin/skills/pull/9) [`f762683`](https://github.com/yasuguin/skills/commit/f76268343190211075008e7859ae3c13205d2c0f) Thanks [@yasuguin](https://github.com/yasuguin)! - writing-ja-gemini, output-style-shindan, image-gen: add (Gemini via gemini-api or gmn); safety-guard: stop a commit after another session switched the branch

- [#7](https://github.com/yasuguin/skills/pull/7) [`f90ca7d`](https://github.com/yasuguin/skills/commit/f90ca7d2cc5ba4be037266fc388c8e3fa29593ff) Thanks [@yasuguin](https://github.com/yasuguin)! - skill-kaizen: check code, eval and structure drift in the self-review, and remove duplicated rules

- [#8](https://github.com/yasuguin/skills/pull/8) [`8972535`](https://github.com/yasuguin/skills/commit/89725354c27c46e85b92cefba84a6dcf1bf4c3ff) Thanks [@yasuguin](https://github.com/yasuguin)! - Split pane delivery out of agent-orchestrate into a new pane-send skill and move conditional steps to references

### Patch Changes

- [#3](https://github.com/yasuguin/skills/pull/3) [`528084e`](https://github.com/yasuguin/skills/commit/528084e6f480e07584be8f05991aa60a08bc6142) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: check_delivery scans every untracked file

- [#6](https://github.com/yasuguin/skills/pull/6) [`bfaf201`](https://github.com/yasuguin/skills/commit/bfaf201e1491444a9b13a4cf1e576f50524b3a76) Thanks [@yasuguin](https://github.com/yasuguin)! - agent-orchestrate: rewrite and reorganize the docs in plain Japanese and fix the flow diagram

- [#1](https://github.com/yasuguin/skills/pull/1) [`106b0de`](https://github.com/yasuguin/skills/commit/106b0de453e6d8d52e207fa97e2b79a9b3cbad98) Thanks [@yasuguin](https://github.com/yasuguin)! - README: list skills and plugins in alphabetical order

- [#4](https://github.com/yasuguin/skills/pull/4) [`21018fb`](https://github.com/yasuguin/skills/commit/21018fb6f06d8bd7470dcc5b2ecbc72cc9c15d0b) Thanks [@yasuguin](https://github.com/yasuguin)! - safety-guard, push-guard, gcloud-readonly, orphan-reaper: close bypasses found in review

## 1.0.0

First release of the skills and Claude Code plugins.
