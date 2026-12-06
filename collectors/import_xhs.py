
#!/usr/bin/env python3

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "signals.json"

ALLOWED_DOMAINS = {
    "xiaohongshu.com",
    "www.xiaohongshu.com",
    "xhslink.com",
    "www.xhslink.com",
    "xhslink.cn",
    "www.xhslink.cn",
    "rednote.com",
    "www.rednote.com",
}

ALLOWED_CATEGORIES = {
    "models",
    "research",
    "compilers",
    "runtimes",
    "hardware",
    "infrastructure",
    "agents",
    "applications",
}


def required_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Missing required input: {name}")
    return value


def validate_url(value):
    parsed = urlparse(value)

    if parsed.scheme != "https":
        raise ValueError("The post URL must use HTTPS.")

    hostname = (parsed.hostname or "").lower()
    if hostname not in ALLOWED_DOMAINS:
        raise ValueError("Unsupported Xiaohongshu URL domain.")

    return value


def clean_text(value):
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def main():
    raw_url = os.getenv("XHS_URL", "").strip()
    post_url = validate_url(raw_url) if raw_url else ""
    
    title = clean_text(required_env("XHS_TITLE"))
    content = clean_text(required_env("XHS_CONTENT"))
    category = required_env("XHS_CATEGORY").lower()
    image_url = os.environ.get("XHS_IMAGE_URL", "").strip()

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid category.")

    if image_url:
        parsed_image = urlparse(image_url)
        if parsed_image.scheme != "https":
            raise ValueError("Image URL must use HTTPS.")

    now = datetime.now(timezone.utc).isoformat()
    summary = content[:400]
    if len(content) > 400:
        summary = summary.rsplit(" ", 1)[0] + "..."

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    if DATA_FILE.exists():
        signals = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    else:
        signals = []

    if not isinstance(signals, list):
        raise ValueError("signals.json must contain a JSON array.")

    if any(item.get("url") == post_url for item in signals):
        print("This post has already been imported.")
        return
    
    # Use URL as identity when available; otherwise use title + content.
    identity = post_url or f"{title}\n{content}"
    post_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
    if post_url and any(item.get("url") == post_url for item in signals):
        print("Post already exists.")
        return
        
    signal = {
        "id": post_id,
        "title": title,
        "url": post_url,
        "source": "Xiaohongshu",
        "category": category,
        "summary": summary,
        "content": content,
        "published_at": now,
        "collected_at": now,
    }

    if image_url:
        signal["image"] = image_url

    signals.insert(0, signal)

    DATA_FILE.write_text(
        json.dumps(signals, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Imported successfully: {title}")
    print(f"Category: {category}")
    print(f"Total signals: {len(signals)}")


if __name__ == "__main__":
    main()
