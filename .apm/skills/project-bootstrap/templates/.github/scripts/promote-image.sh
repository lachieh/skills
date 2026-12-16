#!/usr/bin/env bash
# Alias the exact staged manifest in GHCR without pulling or rebuilding layers.
set -euo pipefail
image=${IMAGE:?}
digest=${STAGED_DIGEST:?}
version=${GITHUB_REF_NAME#<scope>/server@}
[[ $GITHUB_REF_NAME == <scope>/server@* && $version =~ ^[0-9]{4}\.[0-9]{2}\.[0-9]{2}(\.[0-9]+)?$ ]] ||
  { echo 'Expected a release tag.' >&2; exit 1; }

check_digest() {
  local actual
  actual=$(docker buildx imagetools inspect "$image:$1" --format '{{json .Manifest}}' | jq -er .digest)
  [[ $actual == "$digest" ]] ||
    { echo "::error::$image:$1 has digest $actual, expected $digest." >&2; exit 1; }
}

check_digest "sha-${GITHUB_SHA:?}"
docker buildx imagetools create --prefer-index=false \
  --tag "$image:$version" --tag "$image:latest" "$image@$digest"
check_digest "$version"
check_digest latest
