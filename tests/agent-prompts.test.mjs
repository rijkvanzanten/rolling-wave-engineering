import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const phases = new Map([
  ['rolling-wave-shaper', 'shape-project'],
  ['rolling-wave-preparer', 'prepare-next-slice'],
  ['rolling-wave-implementer', 'implement-slice'],
  ['rolling-wave-lead', 'deliver-slice'],
  ['rolling-wave-finalizer', 'finalize-slice'],
  ['rolling-wave-completer', 'complete-slice'],
  ['rolling-wave-critic', 'grill-me'],
]);

function methodBody(phase) {
  const source = readFileSync(`skills/${phase}/SKILL.md`, 'utf8');
  return source.replace(/^---\n[\s\S]*?\n---\n+/, '').trim();
}

test('every dedicated agent carries the substantive upstream method', () => {
  const expected = {
    'rolling-wave-shaper': /finish line/i,
    'rolling-wave-preparer': /Final Readiness/,
    'rolling-wave-implementer': /minimum-implementation ladder/,
    'rolling-wave-lead': /Preserve phase ownership/,
    'rolling-wave-finalizer': /Classify each confirmed finding/,
    'rolling-wave-completer': /explicit user completion/i,
    'rolling-wave-critic': /Pressure-Test/i,
  };
  for (const [agent, phase] of phases) {
    const prompt = readFileSync(`agents/${agent}.md`, 'utf8');
    assert.ok(methodBody(phase).length > 1_000, `${phase} source should remain substantive`);
    assert.match(prompt, expected[agent]);
    assert.ok(prompt.length > 8_000, `${agent} prompt should remain substantive`);
    assert.match(prompt, /Multica execution contract/);
    assert.match(prompt, /multica project create/);
    assert.match(prompt, /multica issue create/);
    assert.match(prompt, /multica issue runs/);
  }
});

test('agent prompts delegate lifecycle to Multica rather than an OpenCode runner', () => {
  for (const agent of phases.keys()) {
    const prompt = readFileSync(`agents/${agent}.md`, 'utf8');
    assert.match(prompt, /The daemon starts runs/);
    assert.doesNotMatch(prompt, /\bopencode run\b/);
    assert.doesNotMatch(prompt, /multica\.mjs/);
    assert.doesNotMatch(prompt, /rolling_wave\./);
    assert.doesNotMatch(prompt, /\$[A-Za-z]|\.md\b|gpt-|reasoning_effort|model=/i);
    assert.doesNotMatch(prompt, /\bskill(s)?\b/i);
    assert.match(prompt, /Agents use these built-in issue statuses/);
    assert.match(prompt, /`done` is human-only/);
    assert.doesNotMatch(prompt, /multica issue status <issue-id> (done|cancelled)/);
  }
});

test('lead routes phases on squad-owned issues while completion remains human-owned', () => {
  const prompt = readFileSync('agents/rolling-wave-lead.md', 'utf8');
  assert.match(prompt, /one squad-owned program issue/);
  assert.match(prompt, /Never create shaping, preparation, critique, implementation, finalization, or completion child issues/);
  assert.match(prompt, /mention the preparer on that same issue/);
  assert.match(prompt, /human approves by replying to that checkpoint comment/);
  assert.match(prompt, /implementation-readiness checkpoint/);
  assert.match(prompt, /Optionally mention the critic after preparation only when/);
  assert.match(prompt, /leaves the slice `in_review` for the human's final action/);
  assert.doesNotMatch(prompt, /phase task|child tasks|shaping task|preparation task/i);
});

test('phase agents return structured same-issue handoffs', () => {
  for (const agent of phases.keys()) {
    const prompt = readFileSync(`agents/${agent}.md`, 'utf8');
    assert.match(prompt, /structured handoff comment without mentioning another member/);
    assert.doesNotMatch(prompt, /phase task|child tasks|ready for review|ready ->/i);
  }

  const completer = readFileSync('agents/rolling-wave-completer.md', 'utf8');
  assert.match(completer, /Never perform the `done` transition yourself/);
  assert.doesNotMatch(completer, /Mark the parent slice `done`/);
});

test('blocked is reserved for work that needs a human unblock', () => {
  for (const agent of phases.keys()) {
    const prompt = readFileSync(`agents/${agent}.md`, 'utf8');
    assert.match(prompt, /`blocked` means work cannot continue without a human/);
    assert.match(prompt, /exact blocker, attempted work, evidence, and requested unblock/);
  }
  const lead = readFileSync('agents/rolling-wave-lead.md', 'utf8');
  assert.match(lead, /restores the issue to `todo` or `in_progress`/);
});

test('prompts carry explicit bootstrap, context, repository, and idempotency contracts', () => {
  for (const agent of phases.keys()) {
    const prompt = readFileSync(`agents/${agent}.md`, 'utf8');
    assert.match(prompt, /read it, its parent chain, all relevant comments, run history, project, and project resources/);
    assert.match(prompt, /approved shape\/checkpoint comment IDs/);
    assert.match(prompt, /repository matrix of resource ID, repository, execution mode, base\/ref, branch, and commit/);
    assert.match(prompt, /stable key/);
    assert.match(prompt, /--no-start/);
  }
});

test('adapted lifecycle and artifact guidance is embedded too', () => {
  const shaper = readFileSync('agents/rolling-wave-shaper.md', 'utf8');
  assert.match(shaper, /Rolling-Wave Lifecycle/);
  assert.match(shaper, /Rolling-Wave Issue State/);

  const implementer = readFileSync('agents/rolling-wave-implementer.md', 'utf8');
  assert.match(implementer, /Implementation Handoff/);

  const finalizer = readFileSync('agents/rolling-wave-finalizer.md', 'utf8');
  assert.match(finalizer, /Finalization Checklist/);
});
