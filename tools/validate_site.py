"""Dependency-free validation of the published static CodeForge pages.

Usage: python work/validate_site.py [site_directory] [report_json]
Only root HTML pages and the resources they reference are treated as published pages.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path: Path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = []
        self.refs = []
        self.images = []
        self.inputs = []
        self.labels = []
        self.headings = []
        self.lang = None
        self.titles = 0
        self.descriptions = 0
        self.viewports = 0
        self.label_depth = 0
        self.errors = []
        self.feed(path.read_text(encoding="utf-8-sig"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.titles += 1
        if tag == "meta":
            self.descriptions += a.get("name") == "description" and bool(a.get("content"))
            self.viewports += a.get("name") == "viewport" and bool(a.get("content"))
        if tag == "h1":
            self.headings.append(line)
        for attr in ("href", "src", "poster"):
            if a.get(attr) is not None:
                self.refs.append((tag, attr, a[attr], line))
        if a.get("srcset"):
            for item in a["srcset"].split(","):
                if item.strip():
                    self.refs.append((tag, "srcset", item.strip().split()[0], line))
        if tag == "img":
            self.images.append(a)
            if "alt" not in a:
                self.errors.append(f"line {line}: image lacks alt attribute")
        if tag == "label":
            self.label_depth += 1
        if tag == "input" and a.get("type") not in ("submit", "button", "hidden"):
            self.inputs.append({**a, "_wrapped_label": self.label_depth > 0})
        if tag in ("select", "textarea"):
            self.inputs.append({**a, "_wrapped_label": self.label_depth > 0})
        if tag == "label" and a.get("for"):
            self.labels.append(a["for"])
        if tag == "a" and a.get("target") == "_blank":
            rel = set(a.get("rel", "").split())
            if "noopener" not in rel:
                self.errors.append(f"line {line}: external blank-target link lacks noopener")

    def handle_endtag(self, tag):
        if tag == "label":
            self.label_depth = max(0, self.label_depth - 1)


def validate(root: Path):
    root = root.resolve()
    pages = {p.resolve(): Page(p) for p in root.glob("*.html")}
    errors = []
    warnings = []
    local_refs = set()
    external = set()
    for path, page in list(pages.items()):
        prefix = path.name
        errors.extend(f"{prefix}: {e}" for e in page.errors)
        for value, count in Counter(page.ids).items():
            if count > 1:
                errors.append(f"{prefix}: duplicate id {value!r} ({count} occurrences)")
        if not page.lang:
            errors.append(f"{prefix}: missing document language")
        if len(page.headings) != 1:
            errors.append(f"{prefix}: expected one h1; found {len(page.headings)}")
        if page.titles != 1:
            errors.append(f"{prefix}: expected one title; found {page.titles}")
        if not page.descriptions:
            errors.append(f"{prefix}: missing meta description")
        if not page.viewports:
            errors.append(f"{prefix}: missing viewport")
        for field in page.inputs:
            if not (field.get("_wrapped_label") or field.get("id") in page.labels or field.get("aria-label") or field.get("aria-labelledby")):
                errors.append(f"{prefix}: form field {field.get('id')!r} has no label")
        for tag, attr, value, line in page.refs:
            if not value or value == "#":
                errors.append(f"{prefix}:{line}: empty/placeholder {attr}")
                continue
            try:
                url = urlsplit(value)
            except ValueError as exc:
                errors.append(f"{prefix}:{line}: invalid URL {value!r}: {exc}")
                continue
            if url.scheme in ("http", "https") or url.netloc:
                external.add(value)
                if url.netloc == "wa.me" and not re.fullmatch(r"/\d+", url.path):
                    errors.append(f"{prefix}:{line}: malformed WhatsApp phone in {value}")
                continue
            if url.scheme in ("data", "mailto", "tel", "blob"):
                continue
            if url.scheme:
                errors.append(f"{prefix}:{line}: unsupported URL scheme {url.scheme}")
                continue
            target = (root / unquote(url.path.lstrip("/")) if url.path.startswith("/") else path.parent / unquote(url.path)).resolve() if url.path else path
            local_refs.add(str(target))
            if not target.exists():
                errors.append(f"{prefix}:{line}: missing {attr} target {value!r}")
                continue
            if url.fragment and target.suffix.lower() == ".html":
                if target not in pages:
                    pages[target] = Page(target)
                if unquote(url.fragment) not in pages[target].ids:
                    errors.append(f"{prefix}:{line}: missing fragment #{url.fragment} in {target.name}")
        for image in page.images:
            if not image.get("width") or not image.get("height"):
                warnings.append(f"{prefix}: image {image.get('src')} lacks explicit dimensions")
    css_refs = set()
    stylesheets = {Path(ref) for ref in local_refs if Path(ref).suffix.lower() == ".css" and Path(ref).exists()}
    checked_css = set()
    while stylesheets:
        css = stylesheets.pop()
        if css in checked_css:
            continue
        checked_css.add(css)
        for raw in re.findall(r"url\(\s*['\"]?([^'\")]+)", css.read_text(encoding="utf-8-sig")):
            if raw.startswith(("data:", "http:", "https:", "#")):
                continue
            target = (css.parent / unquote(urlsplit(raw.strip()).path)).resolve()
            css_refs.add(str(target))
            if not target.exists():
                errors.append(f"{css.relative_to(root)}: missing CSS resource {raw}")
            elif target.suffix.lower() == ".css":
                stylesheets.add(target)
    return {
        "site": str(root),
        "pages": len(pages),
        "local_reference_targets": len(local_refs),
        "css_reference_targets": len(css_refs),
        "external_links": len(external),
        "errors": errors,
        "warnings": sorted(set(warnings)),
        "passed": not errors,
    }


if __name__ == "__main__":
    site = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Users\Usuario\OneDrive\Desktop\ARTICULO\sitio")
    report = validate(site)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["passed"] else 1)
