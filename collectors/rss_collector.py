import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import feedparser

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "config" / "sources.json"
OUTPUT_FILE = ROOT / "data" / "signals.json"


def make_id(url: str) -> str:
    return hashlib.sha256(url.strip().encode()).hexdigest()[:16]


def collect():
    config = json.loads(SOURCE_FILE.read_text(encoding="utf-8"))
    signals_by_url = {}

    for source in config["sources"]:
        print(f"Fetching: {source['name']}")

        try:
            feed = feedparser.parse(source["url"])

            if feed.bozo and not feed.entries:
                print(f"WARNING: Failed to parse {source['name']}")
                continue

            for entry in feed.entries:
                url = entry.get("link", "").strip()
                if not url or url in signals_by_url:
                    continue

                signals_by_url[url] = {
                    "id": make_id(url),
                    "title": entry.get("title", ""),
                    "url": url,
                    "source": source["name"],
                    "category": source["category"],
                    "summary": entry.get("summary", ""),
                    "published_at": entry.get("published", ""),
                    "collected_at": datetime.now(
                        timezone.utc
                    ).isoformat(),
                }

            print(f"  Retrieved: {len(feed.entries)} entries")

        except Exception as error:
            print(f"ERROR: {source['name']}: {error}")

    signals = list(signals_by_url.values())

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(signals, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"Total unique signals: {len(signals)}")


if __name__ == "__main__":
    collect()
