#!/usr/bin/env bash
# Print the digest recorded by the successful staging job. Both Release
# (before tagging) and CD (including retries from a tag) check these receipts.
set -euo pipefail
repo=${GITHUB_REPOSITORY:?}
sha=${GITHUB_SHA:?}

fail() {
  echo "::error::$1" >&2
  exit 1
}

ci=$(gh api "repos/$repo/actions/workflows/ci.yml/runs?event=push&branch=main&head_sha=$sha&per_page=1")
jq -e --arg sha "$sha" '.workflow_runs[0] | .head_sha == $sha and .status == "completed" and .conclusion == "success"' <<< "$ci" >/dev/null ||
  fail "The main CI build and tests must pass for $sha before release."

# A rollback can record a deployment with the same Git SHA while running a
# different image. Require the CD job and its exact registry digest as well.
deployment=$(gh api "repos/$repo/deployments?environment=staging&per_page=1")
id=$(jq -er --arg sha "$sha" '.[0] | select(.sha == $sha and .ref == "main") | .id' <<< "$deployment") ||
  fail "Stage main at $sha before releasing it."
statuses=$(gh api "repos/$repo/deployments/$id/statuses")
url=$(jq -er '.[0] | select(.state == "success") | .log_url' <<< "$statuses") ||
  fail "Staging deployment $id has not succeeded."
[[ $url =~ /job/([0-9]+)$ ]] || fail "Missing staging job for deployment $id."
job=$(gh api "repos/$repo/actions/jobs/${BASH_REMATCH[1]}")
digest=$(jq -er --arg sha "$sha" '
  select(.workflow_name == "CD" and .head_sha == $sha and .conclusion == "success")
  | .name | capture("^Deploy staging \\((?<digest>sha256:[a-f0-9]{64})\\)$").digest
' <<< "$job") || fail "Missing staged image digest for $sha. Run staging CD on main."
echo "$digest"
