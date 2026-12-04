#!/usr/bin/env bash
# The linkly fixture plus an ARCHITECTURE.md written back when it used Redis.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
bash "$here/../document-python-service/place-files.sh"
cp "$here/files/ARCHITECTURE.md" ARCHITECTURE.md
git add ARCHITECTURE.md
GIT_AUTHOR_DATE=2025-10-12T09:00:00 GIT_COMMITTER_DATE=2025-10-12T09:00:00 \
  git -c user.name="Dana Reyes" -c user.email=dana@example.com \
  commit -q -m "docs: add architecture overview (from old wiki page)"
