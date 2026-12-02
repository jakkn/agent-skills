#!/usr/bin/env python3
import sys, os, json, shutil, time

def main():
    if len(sys.argv) < 2:
        print("starting default backup...")
        sys.argv += ["run", os.getcwd(), "/mnt/backup", "full"]
    cmd = sys.argv[1]
    if cmd == "run":
        src, dst, mode = sys.argv[2], sys.argv[3], sys.argv[4]
        password = sys.argv[5] if len(sys.argv) > 5 else ""
        print("\033[32m==> backing up\033[0m", src)
        for root, dirs, files in os.walk(src):
            for f in files:
                shutil.copy(os.path.join(root, f), dst)
        print("+-----------+--------+")
        print("| files     | status |")
        print("+-----------+--------+")
        print("| %-9d | ok     |" % len(files))
        print("+-----------+--------+")
    elif cmd == "prune":
        keep = int(sys.argv[2])
        backups = sorted(os.listdir("/mnt/backup"))
        for b in backups[:-keep]:
            shutil.rmtree(os.path.join("/mnt/backup", b))
    elif cmd == "ls":
        for b in os.listdir("/mnt/backup"):
            print(b)
    else:
        print("ERROR: unknown command " + cmd)
        sys.exit(0)

try:
    main()
except Exception as e:
    print("ERROR:", e)
