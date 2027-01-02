#!/usr/bin/env python3
"""Keep the "Last updated" line under each results heading on fpgaconvnet.html correct.

For each section listed in SECTIONS the script fingerprints the results tables (only the tables, so
rewording a paragraph does not count). When a fingerprint differs from the one saved in
data/results_dates.json, the section's date is set to today. Run it after editing results;
tools/seo.py runs it for you.
"""
import hashlib
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "fpgaconvnet.html"
STORE = ROOT / "data" / "results_dates.json"

# key: (heading that opens the section, heading that closes it)
SECTIONS = {
    "imagenet": ("<h3>ImageNet results</h3>", "<h3>Object detection"),
    "detection": ("<h3>Object detection", "<h3>Semantic segmentation"),
    "segmentation": ("<h3>Semantic segmentation", "<h3>MLPerf Tiny benchmark</h3>"),
}
LINE = re.compile(r'<p class="fcn-updated">.*?</p>')


def pretty(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def run():
    s = PAGE.read_text(encoding="utf8")
    store = json.loads(STORE.read_text(encoding="utf8")) if STORE.exists() else {}
    for key, (start, end) in SECTIONS.items():
        i = s.index(start)
        j = s.index(end, i + len(start))
        body = s[i:j]
        tables = "".join(re.findall(r"<table.*?</table>", body, flags=re.S))
        fp = hashlib.sha1(tables.encode("utf8")).hexdigest()[:12]
        if store.get(key, {}).get("hash") != fp:
            store[key] = {"hash": fp, "date": date.today().isoformat()}
        iso = store[key]["date"]
        line = f'<p class="fcn-updated">Last updated: <time datetime="{iso}">{pretty(iso)}</time></p>'
        head_end = body.index("</h3>") + len("</h3>")
        rest = LINE.sub("", body[head_end:], count=1) if body[head_end:].startswith('<p class="fcn-updated">') else body[head_end:]
        s = s[:i] + body[:head_end] + line + rest + s[j:]
    PAGE.write_text(s, encoding="utf8")
    STORE.write_text(json.dumps(store, indent=2) + "\n", encoding="utf8")
    return {k: v["date"] for k, v in store.items()}


if __name__ == "__main__":
    print("Results last updated:", run())
