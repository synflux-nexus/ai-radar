import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import feedparser

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "config" / "sources.json"
OUTPUT_FILE = ROOT / "data" / "signals.json"


def make_id(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()[:16]


def collect():
    config = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    signals = []

    for source in config["sources"]:
        feed = feedparser.parse(source["url"])

        for entry in feed.entries:
            url = entry.get("link", "")
            if not url:
                continue

            signals.append({
                "id": make_id(url),
                "title": entry.get("title", ""),
                "url": url,
                "source": source["name"],
                "category": source["category"],
                "summary": entry.get("summary", ""),
                "published_at": entry.get("published", ""),
                "collected_at": datetime.now(timezone.utc).isoformat(),
            })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(signals, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Collected {len(signals)} signals.")


if __name__ == "__main__":
    collect()
