// Retired worktree: only the graph-decisions checkout owns competition actions.
import { relative, isAbsolute, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../', import.meta.url));
const reason = 'Direct DuckBench submission blocked. Use ~/.omp/wt/graph-decisions-duckbench-rir-e09-launch/sop-package/competition.md and scripts/rl/submit.py.';

type Handler = (event: { toolName: string; input?: { command?: string } }, ctx: { cwd?: string }) => { block: true; reason: string } | undefined;

export default function retired(pi: { on(name: 'tool_call', fn: Handler): void }) {
  pi.on('tool_call', ({ toolName, input }, ctx) => {
    const rel = relative(root, resolve(ctx.cwd ?? process.cwd()));
    if (rel === '..' || rel.startsWith('..' + sep) || isAbsolute(rel)) return;
    if (/duckbench.*submit/i.test(toolName) || (toolName === 'bash' &&
        /(?:^|[\s;&|/(])duckbench(?:@[^\s]+|\/dist\/main\.js)?["']?\s+["']?submit\b/.test(input?.command ?? ''))) {
      return { block: true, reason };
    }
  });
}
