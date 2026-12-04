import argparse
import sys

from linkly import app
from linkly.api.server import serve
from linkly.core.shortener import InvalidURL, NotFound
from linkly.storage import db


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="linkly")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8080)
    sub.add_parser("migrate")
    sh = sub.add_parser("shorten")
    sh.add_argument("url")
    st = sub.add_parser("stats")
    st.add_argument("code")
    args = p.parse_args(argv)

    settings, service, worker = app.build()
    if args.cmd == "migrate":
        print(f"applied {db.migrate(settings.db_path)} migration(s)")
        return 0
    try:
        if args.cmd == "shorten":
            link = service.shorten(args.url)
            print(f"{settings.base_url}/{link.code}")
        elif args.cmd == "stats":
            s = service.stats(args.code)
            print(f"{s.code} -> {s.target_url}: {s.clicks} clicks")
        elif args.cmd == "serve":
            worker.start()
            httpd = serve(service, settings.base_url, args.host, args.port)
            print(f"listening on {args.host}:{args.port}", file=sys.stderr)
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                httpd.server_close()
                worker.stop()
    except (InvalidURL, NotFound) as e:
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
