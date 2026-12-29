#!/bin/sh
# On Vercel, exit 0 skips the deployment. Build when history is unavailable.
set -eu
cd "$(git rev-parse --show-toplevel)"
previous=${VERCEL_GIT_PREVIOUS_SHA:-}
[ -n "$previous" ] || exit 1
git diff --quiet "$previous" HEAD -- www registry/film/config.ts registry/film/releases.json registry/cdn.ts registry/catalog.ts registry/artwork.ts registry/order.yml registry/order.ts bun.lock package.json llms.txt ':(glob)film-*/README.md'
