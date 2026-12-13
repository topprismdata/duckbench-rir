import { expect, test } from 'bun:test';
import { resolve } from 'node:path';
import retired from '../../.omp/extensions/retired-duckbench';

const cwd = resolve(import.meta.dir, '../..');
test('retired checkout blocks direct submissions only in scope', () => {
  let guard: Parameters<Parameters<typeof retired>[0]['on']>[1];
  retired({ on(name, handler) { expect(name).toBe('tool_call'); guard = handler; } });
  const check = (command: string, dir = cwd) => guard({toolName:'bash', input:{command}}, {cwd:dir});
  for (const cmd of ['duckbench submit wheel x', 'node /libs/duckbench/dist/main.js submit wheel x', 'cd kit && ../.bin/duckbench submit wheel x']) {
    expect(check(cmd, cwd + '/duck-rl')?.block).toBe(true);
    expect(check(cmd, cwd + '-other')).toBeUndefined();
  }
  expect(check('duckbench leaderboard wheel')).toBeUndefined();
  expect(check('python3.12 scripts/rl/submit.py --decision-id DEC:1')).toBeUndefined();
});

test('cross-directory legacy launch is refused before kit imports, including detach', () => {
  for (const args of [[], ['--detach'], ['--resume', 'weights.pt'], ['--help']]) {
    const p = Bun.spawnSync(['python3.12', '-S', cwd + '/duck-rl/train.py', ...args], {cwd:'/tmp'});
    expect(p.exitCode).toBe(args[0] === '--help' ? 0 : 3);
    expect(p.stderr.toString() + p.stdout.toString()).toContain('sop-package/competition.md');
  }
});
