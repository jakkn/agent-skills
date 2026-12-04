# Architecture

linkly is a URL shortener: you give it a long URL, it gives you a short code,
and visiting `/<code>` redirects to the long URL.

## Glossary

- **code**: the short, base62 identifier in a short URL.
- **target**: the long URL a code points at.
- **click**: one visit to a short URL.

## Codemap

- `linkly/core/codes.py`: turns a link id into a code (salted, base62).
- `linkly/core/shortener.py`: `LinkService`, the only way in for the web and
  CLI layers.
- `linkly/web.py`: the HTTP handlers (create, redirect, stats).
- `linkly/cache.py`: `RedisCache`, caches code -> target in Redis with a
  24h TTL. Configure with `LINKLY_REDIS_URL`.
- `linkly/storage/`: SQLite connection, migrations and `LinkRepository`.
- `linkly/cli.py`: `serve`, `migrate`, `shorten`, `stats`.

## Redirect flow

1. `web.py` parses the code from the path.
2. `LinkService.resolve` checks Redis, then SQLite on a miss.
3. The click is written to the `clicks` table with
   `LinkRepository.insert_clicks` before the redirect is sent, so stats are
   always exact.
4. The handler returns a 302.

## Invariants

- Codes are never reused: they're derived from the row id.
- All SQL lives in `linkly/storage/repo.py`.
- Click counts are exact.
