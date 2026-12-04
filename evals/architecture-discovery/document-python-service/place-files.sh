#!/usr/bin/env bash
# Builds the linkly fixture repo in the current directory with a staged git history.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
F="$here/files"; H="$here/history"
git init -q -b main .
commit() { # date, message, paths...
  local d="$1" m="$2"; shift 2
  git add "$@"
  GIT_AUTHOR_DATE="$d" GIT_COMMITTER_DATE="$d" \
    git -c user.name="Dana Reyes" -c user.email=dana@example.com commit -q -m "$m"
}
put() { mkdir -p "$(dirname "$2")"; cp "$1" "$2"; }

for f in pyproject.toml README.md linkly/__init__.py linkly/config.py linkly/core/__init__.py \
         linkly/core/models.py linkly/core/codes.py linkly/storage/__init__.py \
         linkly/storage/db.py linkly/storage/repo.py; do put "$F/$f" "$f"; done
commit 2025-03-02T10:00:00 "initial: link model, base62 codes, sqlite storage" .

put "$F/linkly/api/__init__.py" linkly/api/__init__.py
put "$F/linkly/api/server.py" linkly/api/server.py
put "$H/shortener_sync.py" linkly/core/shortener.py
put "$F/linkly/cli.py" linkly/cli.py
commit 2025-03-09T15:30:00 "add LinkService, http api (stdlib server) and cli" .

put "$H/cache_redis.py" linkly/cache.py
commit 2025-04-01T09:12:00 "cache resolved links in redis

Redirect latency was dominated by sqlite lookups; cache code -> url." .

put "$F/tests/test_codes.py" tests/test_codes.py
put "$F/tests/test_shortener.py" tests/test_shortener.py
put "$F/.github/workflows/ci.yml" .github/workflows/ci.yml
commit 2025-05-20T11:00:00 "tests and ci" .

put "$F/linkly/cache.py" linkly/cache.py
put "$F/linkly/config.py" linkly/config.py
sed -i 's/RedisCache as LRUCache/LRUCache/' linkly/core/shortener.py
commit 2025-07-14T16:45:00 "replace redis cache with in-process LRU

We only ever run a single node, and redis was the one external service we
had to operate. Links are immutable, so a local cache never needs
invalidation." .

for f in linkly/events.py linkly/worker.py linkly/app.py linkly/core/shortener.py \
         linkly/storage/repo.py linkly/cli.py; do put "$F/$f" "$f"; done
commit 2025-09-03T13:20:00 "record clicks asynchronously

Under load, redirects blocked on sqlite write locks while inserting click
rows. Clicks now go through an in-memory queue that a background worker
drains in batches. Trade-off: clicks still queued when the process dies are
lost; counts are best-effort." .

