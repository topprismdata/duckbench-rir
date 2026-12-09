#!/bin/bash
# Wrapper for the duckbench CLI (Node program) with DUCKBENCH_HOME set.
# Usage: scripts/db.sh <challenge> <subcommand> [args...]
# e.g. scripts/db.sh simulate steps submissions/foo/submission.json --seeds 8-39
export DUCKBENCH_HOME="$PWD/../.duckbench-home"
exec /Users/guohongbin/.local/bin/node \
  "$PWD/../sources/dbcli/node_modules/duckbench/dist/main.js" "$@"
