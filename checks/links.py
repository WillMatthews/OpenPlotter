"""Check local inline Markdown links and images against the Git index."""

import posixpath
import re
from pathlib import Path
from subprocess import check_output
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()]*\))+))(?:\s+\"[^\"]*\")?\)")


def links(body):
    fence = None
    for i, line in enumerate(body.splitlines(), 1):
        if mark := re.match(r"^\s*(`{3,}|~{3,})", line):
            if not fence:
                fence = mark[1]
            elif mark[1].startswith(fence):
                fence = None
            continue
        if not fence:
            for match in LINK.finditer(line):
                url = urlsplit(match[1] or match[2])
                if not (url.scheme or url.netloc) and url.path:
                    yield i, unquote(url.path)


def main():
    files = set(
        check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    ) - {""}
    paths = files | {str(parent) for f in files for parent in Path(f).parents}
    bad = total = 0
    for name in sorted(files):
        if not name.lower().endswith(".md"):
            continue
        source = ROOT / name
        for line, path in links(source.read_text()):
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
            total += 1
            if target not in paths or not (ROOT / target).exists():
                bad += 1
                print(f"{name}:{line} missing {path}")
    print(f"{total} local Markdown links checked, {bad} unresolved")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
