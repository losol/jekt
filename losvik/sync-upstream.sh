#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Take a new SLOOP: merge isod89/sloop-fm1 into the current branch, then check that JEKT still applies.
#   losvik/sync-upstream.sh [REF]     (default: main; a tag works too)
set -e
cd "$(dirname "$0")/.."
git remote get-url upstream >/dev/null 2>&1 || git remote add upstream https://github.com/isod89/sloop-fm1
git fetch upstream "${1:-main}"
git merge --no-edit FETCH_HEAD
sh losvik/check.sh
