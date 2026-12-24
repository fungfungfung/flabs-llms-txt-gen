#!/usr/bin/env python3
"""flabs-llms-txt-gen: Zero-dependency /llms.txt generator (URL or local docs/ folder).

Web UI: https://eu-compliance-suite-api-w9d7.vercel.app/llms-gen
Auditor: https://eu-compliance-suite-api-w9d7.vercel.app/llms-audit
Batch API: https://apify.com/deft_pumice/ai-search-llms-auditor
"""
from __future__ import annotations

import argparse
import html as html_lib
import os
import re
import ssl
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "Mozilla/5.0 (compatible; flabs-llms-txt-gen/1.0; +https://eu-compliance-suite-api-w9d7.vercel.app/llms-gen)"


def generate_from_docs_dir(docs_dir: str, base_url: str, title: str = "", description: str = "") -> str:
    root = Path(docs_dir)
    md_files = sorted(root.rglob("*.md"))
    site_title = title or root.resolve().name
    site_desc = description or f"Documentation and guides for {site_title}."
    base = base_url.rstrip("/")
    links = []
    for f in md_files:
        txt = f.read_text(encoding="utf-8", errors="ignore")
        hm = re.search(r"^#\s+(.+)$", txt, re.M)
        lbl = hm.group(1).strip() if hm else f.stem.replace("-", " ").replace("_", " ").title()
        rel = f.relative_to(root).with_suffix("").as_posix()
        links.append(f"- [{lbl}]({base}/{rel})")
    lines = [f"# {site_title}", "", f"> {site_desc}", "", "## Documentation"]
    lines.extend(links or [f"- [Home]({base}/)"])
    return "\n".join(lines) + "\n"


def _fetch(url: str, timeout: int = 8) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            return r.read(1_000_000).decode("utf-8", "ignore")
    except Exception:
        return ""


def generate_from_url(url: str, max_links: int = 25) -> str:
    if "://" not in url:
        url = "https://" + url
    p = urllib.parse.urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"
    page = _fetch(origin + "/")
    tm = re.search(r"<title[^>]*>(.*?)</title>", page, re.I | re.S)
    dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)["\']', page, re.I)
    title = html_lib.unescape(re.sub(r"\s+", " ", tm.group(1)).strip()) if tm else p.netloc
    desc = html_lib.unescape(re.sub(r"\s+", " ", dm.group(1)).strip()) if dm else f"Key resources for {p.netloc}."
    sm = _fetch(origin + "/sitemap.xml")
    urls: list[str] = []
    if sm.strip():
        try:
            rt = ET.fromstring(sm.strip())
            urls = [e.text.strip() for e in rt.iter() if e.tag.split("}")[-1].lower() == "loc" and e.text and not e.text.lower().endswith(".xml")][:max_links]
        except ET.ParseError:
            urls = []
    lines = [f"# {title}", "", f"> {desc}", "", "## Key Pages"]
    for u in urls:
        lbl = urllib.parse.urlparse(u).path.strip("/").split("/")[-1].replace("-", " ").title() or "Home"
        lines.append(f"- [{lbl}]({u})")
    if not urls:
        lines.append(f"- [Home]({origin}/)")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate llmstxt.org-compliant llms.txt from a URL or local docs directory.")
    ap.add_argument("url", nargs="?", help="Target website URL")
    ap.add_argument("--dir", dest="docs_dir", help="Local Markdown docs directory")
    ap.add_argument("--base-url", default="https://example.com", help="Base URL for --dir mode")
    ap.add_argument("-o", "--output", help="Output file path (defaults to stdout)")
    args = ap.parse_args(argv)
    if args.docs_dir:
        out = generate_from_docs_dir(args.docs_dir, args.base_url)
    elif args.url:
        out = generate_from_url(args.url)
    else:
        ap.error("Provide a URL or --dir <path>.")
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Wrote {args.output} ({len(out)} bytes)")
    else:
        print(out, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
