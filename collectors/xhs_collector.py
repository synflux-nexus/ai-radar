
#!/usr/bin/env python3
"""Extract public metadata from a Xiaohongshu share link."""

import json
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen


ALLOWED_DOMAINS = {
    "xiaohongshu.com",
    "www.xiaohongshu.com",
    "xhslink.com",
    "www.xhslink.com",
    "xhslink.cn",
    "www.xhslink.cn",
}


class MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.in_title = False
        self.title_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "meta":
            key = attrs.get("property") or attrs.get("name")
            value = attrs.get("content")
            if key and value:
                self.meta[key.lower()] = value.strip()

        if tag == "title":
            self.in_title = True

    def handle_data(self, data):
        if self.in_title:
            self.title_text.append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False


def extract_url(text):
    match = re.search(
        r"https?://(?:www\.)?(?:xiaohongshu\.com|xhslink\.com|"
        r"xhslink\.cn)/[^\s]+",
        text,
    )
    if not match:
        raise ValueError("No Xiaohongshu URL found in input.")
    return match.group(0).rstrip("，。；,;)")


def validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS links are accepted.")

    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_DOMAINS:
        raise ValueError(f"Unsupported domain: {host}")


def fetch_page(url):
    request = Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )

    with urlopen(request, timeout=20) as response:
        final_url = response.geturl()
        validate_url(final_url)
        html = response.read(5_000_000).decode("utf-8", errors="replace")

    return final_url, html


def parse_post(share_text):
    url = extract_url(share_text)
    validate_url(url)

    final_url, html = fetch_page(url)

    parser = MetadataParser()
    parser.feed(html)

    meta = parser.meta
    title = (
        meta.get("og:title")
        or meta.get("twitter:title")
        or "Untitled Xiaohongshu Post"
    )
    description = (
        meta.get("og:description")
        or meta.get("description")
        or meta.get("twitter:description")
        or ""
    )
    image = meta.get("og:image") or meta.get("twitter:image")

    return {
        "platform": "xiaohongshu",
        "url": final_url,
        "title": title,
        "description": description,
        "image": image,
        "source": "public_page_metadata",
        "status": (
            "parsed" if description or image
            else "partial"
        ),
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python xhs_collector.py '<share URL or text>'")
        sys.exit(1)

    try:
        result = parse_post(" ".join(sys.argv[1:]))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({
            "platform": "xiaohongshu",
            "status": "failed",
            "error": str(exc),
        }, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
