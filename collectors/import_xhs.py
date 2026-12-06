
#!/usr/bin/env python3

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from xhs_collector import parse_post


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "signals.json"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python collectors/import_xhs.py <URL>")

    post = parse_post(sys.argv[1])

    now = datetime.now(timezone.utc).isoformat()
    post_url = post["url"]

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    if DATA_FILE.exists():
        signals = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    else:
        signals = []

    if not isinstance(signals, list):
        raise ValueError("signals.json must contain a JSON array")

    if any(item.get("url") == post_url for item in signals):
        print(f"Already exists: {post_url}")
        return

    post_id = hashlib.sha256(post_url.encode("utf-8")).hexdigest()[:16]

    signal = {
        "id": post_id,
        "title": post["title"],
        "url": post_url,
        "source": "Xiaohongshu",
        "category": "social",
        "summary": post["description"],
        "published_at": now,
        "collected_at": now,
    }

    signals.insert(0, signal)

    DATA_FILE.write_text(
        json.dumps(signals, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Imported successfully: {signal['title']}")
    print(f"Total signals: {len(signals)}")


if __name__ == "__main__":
    main()
