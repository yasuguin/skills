// grill-visual の scripts/open.sh が、環境ごとの道具でブラウザを開くことを確かめる。
// 公開 skill なので、特定の人の道具(open-url など)を前提にせず、OS の標準のコマンドで開き、無ければ URL を出す。
// 実行: bun test tests/grill-visual
import { describe, expect, test } from 'bun:test';
import { mkdtempSync, writeFileSync, chmodSync, readFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const script = join(import.meta.dir, '../../skills/grill-visual/scripts/open.sh');

// 名前を指定した偽のコマンドだけを置いた PATH で open.sh を動かす。偽のコマンドは受け取った引数を log に書く
function run(fakes, env = {}) {
  const bin = mkdtempSync(join(tmpdir(), 'grill-visual-open-'));
  const log = join(bin, 'log');
  for (const name of fakes) {
    const p = join(bin, name);
    writeFileSync(p, `#!/bin/sh\necho "${name} $*" >> "${log}"\n`);
    chmodSync(p, 0o755);
  }
  const r = Bun.spawnSync(['/bin/sh', script, 'http://localhost:1234/?key=abc'], {
    env: { PATH: bin, ...env }, // 本物の open(/usr/bin)を拾わないよう、偽のコマンドだけを見せる
  });
  return { code: r.exitCode, out: r.stdout.toString(), called: existsSync(log) ? readFileSync(log, 'utf8') : '' };
}

describe('open.sh', () => {
  test('GRILL_VISUAL_OPENER があれば、それに URL を丸ごと渡す', () => {
    const r = run(['my-opener', 'open'], { GRILL_VISUAL_OPENER: 'my-opener' });
    expect(r.code).toBe(0);
    expect(r.called).toBe('my-opener http://localhost:1234/?key=abc\n');
  });

  test('macOS の open があれば open で開く', () => {
    const r = run(['open']);
    expect(r.called).toBe('open http://localhost:1234/?key=abc\n');
  });

  test('Linux の xdg-open、WSL の wslview でも開く', () => {
    expect(run(['xdg-open']).called).toBe('xdg-open http://localhost:1234/?key=abc\n');
    expect(run(['wslview']).called).toBe('wslview http://localhost:1234/?key=abc\n');
  });

  test('開く道具が無ければ失敗にせず、URL を出してユーザーに開いてもらう', () => {
    const r = run([]);
    expect(r.code).toBe(0);
    expect(r.out).toContain('http://localhost:1234/?key=abc');
  });
});
