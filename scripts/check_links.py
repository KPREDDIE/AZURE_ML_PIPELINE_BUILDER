"""Check that every http(s) link in the docs resolves. Run from a normal network:
    python scripts/check_links.py README.md USAGE.md RESOURCES.md
Exit code 1 if any link fails (403 from bot-protected sites is reported as WARN)."""
import re
import sys
import urllib.request
import urllib.error

URL = re.compile(r"https?://[^\s)>\]\"']+")


def check(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "course-link-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return "OK" if r.status < 400 else f"FAIL {r.status}"
    except urllib.error.HTTPError as e:
        return "WARN 403 (bot protection?)" if e.code in (401, 403, 429) else f"FAIL {e.code}"
    except Exception as e:  # noqa: BLE001
        return f"FAIL {type(e).__name__}"


def main(paths: list[str]) -> int:
    urls = sorted({u.rstrip(".,") for p in paths for u in URL.findall(open(p, encoding="utf-8").read())})
    bad = 0
    for u in urls:
        s = check(u)
        bad += s.startswith("FAIL")
        print(f"{s:28} {u}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["README.md", "USAGE.md", "RESOURCES.md"]))
