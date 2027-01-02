import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { afterEach, beforeEach, describe, expect, it } from 'vitest';

const sha = 'a'.repeat(40);
const digest = 'sha256:' + 'b'.repeat(64);
let bin: string;

beforeEach(() => {
  bin = mkdtempSync(join(tmpdir(), 'release-image-'));
  writeFileSync(
    join(bin, 'gh'),
    `#!/bin/sh
case "$2" in
  repos/org/repo/actions/workflows/ci.yml/runs\\?event=push\\&branch=main\\&head_sha=$GITHUB_SHA\\&per_page=1) echo "$CI_RESPONSE" ;;
  repos/org/repo/deployments\\?environment=staging\\&sha=$GITHUB_SHA\\&per_page=1) echo "$DEPLOYMENT" ;;
  repos/org/repo/deployments/13/statuses) echo "$STATUSES" ;;
  repos/org/repo/actions/jobs/42) echo "$JOB" ;;
  *) exit 1 ;;
esac
`,
    { mode: 0o755 },
  );
  writeFileSync(
    join(bin, 'docker'),
    `#!/bin/sh
echo "$*" >> "$LOG"
case "$3" in
  inspect) printf '{"digest":"%s"}' "$REGISTRY_DIGEST" ;;
  create) exit 0 ;;
  *) exit 1 ;;
esac
`,
    { mode: 0o755 },
  );
});
afterEach(() => rmSync(bin, { recursive: true, force: true }));

const job = {
  workflow_name: 'CD',
  head_sha: sha,
  conclusion: 'success',
  name: `Deploy staging (${digest})`,
};
const ci = { head_sha: sha, status: 'completed', conclusion: 'success' };
function run(script: string, overrides: Record<string, string> = {}) {
  return spawnSync('bash', ['.github/scripts/' + script + '.sh'], {
    encoding: 'utf8',
    env: {
      PATH: bin + ':' + process.env.PATH,
      GITHUB_REPOSITORY: 'org/repo',
      GITHUB_SHA: sha,
      GITHUB_REF_NAME: '<scope>/server@2026.12.16.2',
      CI_RESPONSE: JSON.stringify({ workflow_runs: [ci] }),
      DEPLOYMENT: JSON.stringify([{ id: 13, ref: 'main', sha }]),
      STATUSES: JSON.stringify([
        { state: 'success', log_url: 'https://github.com/org/repo/actions/runs/7/job/42' },
      ]),
      JOB: JSON.stringify(job),
      IMAGE: 'ghcr.io/Org/Repo',
      STAGED_DIGEST: digest,
      REGISTRY_DIGEST: digest,
      LOG: join(bin, 'log'),
      ...overrides,
    },
  });
}

describe('release-image', () => {
  it('identifies the image that passed staging for the tested commit', () => {
    const result = run('release-image');
    expect(result.stderr).toBe('');
    expect(result.status).toBe(0);
    expect(result.stdout.trim()).toBe(digest);
  });

  it.each([
    ['missing CI', { CI_RESPONSE: '{"workflow_runs":[]}' }],
    [
      'failed CI',
      { CI_RESPONSE: JSON.stringify({ workflow_runs: [{ ...ci, conclusion: 'failure' }] }) },
    ],
    [
      'unfinished CI',
      { CI_RESPONSE: JSON.stringify({ workflow_runs: [{ ...ci, status: 'in_progress' }] }) },
    ],
    [
      'wrong CI commit',
      { CI_RESPONSE: JSON.stringify({ workflow_runs: [{ ...ci, head_sha: 'other' }] }) },
    ],
    ['unstaged commit', { DEPLOYMENT: '[]' }],
    ['staged from a tag', { DEPLOYMENT: JSON.stringify([{ id: 13, ref: 'v1', sha }]) }],
    ['failed deployment', { STATUSES: '[{"state":"failure"}]' }],
    ['rollback', { JOB: JSON.stringify({ ...job, workflow_name: 'Rollback' }) }],
    ['unrecorded digest', { JOB: JSON.stringify({ ...job, name: 'Deploy staging' }) }],
    ['wrong job commit', { JOB: JSON.stringify({ ...job, head_sha: 'other' }) }],
    ['API failure', { JOB: 'not JSON' }],
  ] as const)('blocks %s', (_, overrides) => {
    const result = run('release-image', overrides);
    expect(result.status).toBe(1);
    expect(result.stdout).toBe('');
  });
});

describe('promote-image', () => {
  it('aliases the staged manifest without a build, download or SHA overwrite', () => {
    const result = run('promote-image');
    expect(result.status).toBe(0);
    const calls = readFileSync(join(bin, 'log'), 'utf8').trim().split('\n');
    expect(calls).toHaveLength(4);
    expect(calls[0]).toContain('inspect ghcr.io/org/repo:sha-' + sha);
    expect(calls[1]).toBe(
      'buildx imagetools create --prefer-index=false --tag ghcr.io/org/repo:2026.12.16.2 --tag ghcr.io/org/repo:latest ghcr.io/org/repo@' +
        digest,
    );
    expect(calls[2]).toContain('inspect ghcr.io/org/repo:2026.12.16.2');
    expect(calls[3]).toContain('inspect ghcr.io/org/repo:latest');
  });
  it('refuses an image that changed after staging', () => {
    const result = run('promote-image', { REGISTRY_DIGEST: 'sha256:' + 'c'.repeat(64) });
    expect(result.status).toBe(1);
    expect(readFileSync(join(bin, 'log'), 'utf8')).not.toContain('create');
  });
  it('refuses a branch dispatch', () => {
    expect(run('promote-image', { GITHUB_REF_NAME: 'main' }).status).toBe(1);
  });
});
