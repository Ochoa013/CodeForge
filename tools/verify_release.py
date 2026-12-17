"""Read-only release audit for CodeForge's static site. No network requests.

Usage: python verify_release.py [SITE_DIRECTORY] [--json REPORT_PATH]
This validates source/assets; browser layout and interaction tests remain separate.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit, parse_qs
import xml.etree.ElementTree as ET

try:
    from PIL import Image
except ImportError:
    Image = None

PHONE = '0969048598'
INT_PHONE = '+593969048598'
WA_PHONE = '593969048598'
DEFAULT_BASE = 'https://ochoa013.github.io/CodeForge/'
# Any Ecuadorian-looking mobile number is checked, so a changed last digit cannot
# evade the display check simply by ceasing to match the expected number.
PHONE_DISPLAY = re.compile(r'(?<!\d)(?:\+?593(?:[\s().-]*\d){9}|0?9(?:[\s().-]*\d){8})(?!\d)')
RASTER = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.ico'}


class Page(HTMLParser):
    def __init__(self, file: Path):
        super().__init__(convert_charrefs=True)
        self.file = file
        self.nodes = []
        self.ids = []
        self.text = []
        self.title = []
        self.scripts = []
        self.hidden_depth = 0
        self.in_title = False
        self.script = None
        self.feed(file.read_text(encoding='utf-8-sig'))

    def handle_starttag(self, tag, attrs):
        node = dict(attrs)
        self.nodes.append((tag, node, self.getpos()[0]))
        if node.get('id'):
            self.ids.append(node['id'])
        if tag == 'title':
            self.in_title = True
        if tag in {'script', 'style'}:
            self.hidden_depth += 1
        if tag == 'script':
            self.script = {'attrs': node, 'text': ''}

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if tag in {'script', 'style'}:
            self.hidden_depth = max(0, self.hidden_depth - 1)
        if tag == 'script' and self.script is not None:
            self.scripts.append(self.script)
            self.script = None

    def handle_data(self, data):
        if self.script is not None:
            self.script['text'] += data
        if self.in_title:
            self.title.append(data)
        if not self.hidden_depth:
            self.text.append(data)


def audit(site: Path, base: str) -> dict:
    errors, warnings = [], []
    checked = Counter()
    pages = {file.name: Page(file) for file in sorted(site.glob('*.html'))}
    wa_messages = set()
    service_messages = defaultdict(set)
    titles, descriptions, phone_schema = {}, {}, []
    base = base.rstrip('/') + '/'
    base_parts = urlsplit(base)
    image_paths = set()
    runtime_paths = set()

    def error(where, message):
        errors.append(f'{where}: {message}')

    def resolve(reference, origin: Path):
        """Return a local asset/page and fragment, or None for a foreign URL."""
        parts = urlsplit(reference)
        if parts.scheme in {'data', 'mailto', 'tel', 'javascript', 'blob'}:
            return None
        if parts.scheme or parts.netloc:
            if parts.netloc != base_parts.netloc or not parts.path.startswith(base_parts.path):
                return None
            relative = unquote(parts.path[len(base_parts.path):])
            target = site / relative
        elif parts.path.startswith('/'):
            relative = unquote(parts.path)
            if relative.startswith(base_parts.path):
                relative = relative[len(base_parts.path):]
            target = site / relative.lstrip('/')
        else:
            target = origin.parent / unquote(parts.path)
        if not parts.path or target.is_dir():
            target = (origin if not parts.path else target / 'index.html')
        return target.resolve(), unquote(parts.fragment)

    def local(reference, origin, where, fragment=False):
        resolved = resolve(reference, origin)
        if resolved is None:
            return
        target, anchor = resolved
        checked['local_references'] += 1
        try:
            target.relative_to(site)
        except ValueError:
            error(where, f'local path leaves site: {reference}')
            return
        if not target.is_file():
            error(where, f'missing local target: {reference}')
            return
        if target.suffix.lower() in RASTER | {'.svg'}:
            image_paths.add(target)
        if fragment and anchor and target.suffix.lower() == '.html':
            target_page = pages.get(target.name)
            if target_page is None or anchor not in target_page.ids:
                error(where, f'unknown target ID: {reference}')
            else:
                checked['fragment_targets'] += 1

    def phone_display(value, where):
        for match in PHONE_DISPLAY.finditer(value):
            checked['visible_phone_occurrences'] += 1
            if match.group() != PHONE:
                error(where, f'phone must display exactly {PHONE}: {match.group()!r}')

    if len(pages) < 8:
        error('site', f'expected at least 8 pages, found {len(pages)}')
    for filename, page in pages.items():
        checked['html_pages'] += 1
        duplicates = [key for key, value in Counter(page.ids).items() if value > 1]
        if duplicates:
            error(filename, f'duplicate IDs: {duplicates}')
        title = ''.join(page.title).strip()
        if not title:
            error(filename, 'missing title')
        elif title in titles:
            error(filename, f'duplicate title with {titles[title]}')
        titles[title] = filename
        phone_display(' '.join(page.text), filename + ' visible text')
        meta = {node.get('name', node.get('property', '')): node.get('content', '')
                for tag, node, _ in page.nodes if tag == 'meta'}
        description = meta.get('description', '').strip()
        if not description:
            error(filename, 'missing meta description')
        elif description in descriptions:
            error(filename, f'duplicate description with {descriptions[description]}')
        descriptions[description] = filename
        if 'width=device-width' not in meta.get('viewport', ''):
            error(filename, 'missing responsive viewport')
        if not any(tag == 'html' and node.get('lang', '').startswith('es') for tag, node, _ in page.nodes):
            error(filename, 'missing Spanish document language')
        if sum(tag == 'h1' for tag, _, _ in page.nodes) != 1:
            error(filename, 'expected one H1')
        canonicals = [node.get('href') for tag, node, _ in page.nodes if tag == 'link' and 'canonical' in node.get('rel', '').split()]
        expected_url = base if filename == 'index.html' else urljoin(base, filename)
        if canonicals != [expected_url]:
            error(filename, f'canonical must be {expected_url}; found {canonicals}')
        for key in ['og:title', 'og:description', 'og:image', 'og:url', 'og:type']:
            if not meta.get(key):
                error(filename, f'missing {key}')
        if meta.get('og:url') and meta['og:url'] != expected_url:
            error(filename, 'og:url differs from canonical')
        if meta.get('og:image'):
            if not urlsplit(meta['og:image']).scheme:
                error(filename, 'og:image must be absolute')
            local(meta['og:image'], page.file, filename + ' og:image')
        for tag, node, line in page.nodes:
            where = f'{filename}:{line}'
            for attr in ['aria-label', 'title', 'alt', 'placeholder']:
                if node.get(attr):
                    phone_display(node[attr], where + ' ' + attr)
            for attr in ['aria-controls', 'aria-labelledby', 'aria-describedby']:
                for target_id in node.get(attr, '').split():
                    if target_id not in page.ids:
                        error(where, f'{attr} points to missing #{target_id}')
            if tag == 'label' and node.get('for') and node['for'] not in page.ids:
                error(where, f'label points to missing #{node["for"]}')
            if tag == 'img':
                checked['image_elements'] += 1
                if 'alt' not in node:
                    error(where, 'image missing alt attribute')
                if not node.get('src'):
                    error(where, 'image missing src')
            if tag == 'a':
                href = node.get('href', '')
                if not href or href == '#':
                    error(where, 'empty/decorative anchor destination')
                elif href.startswith('tel:'):
                    checked['telephone_links'] += 1
                    if href not in {'tel:' + PHONE, 'tel:' + INT_PHONE}:
                        error(where, f'unexpected phone link: {href}')
                elif urlsplit(href).netloc.lower() in {'wa.me', 'www.wa.me'}:
                    checked['whatsapp_links'] += 1
                    parts = urlsplit(href)
                    if parts.path != '/' + WA_PHONE:
                        error(where, f'bad WhatsApp phone path: {parts.path}')
                    message = parse_qs(parts.query).get('text', [''])[0].strip()
                    if not message:
                        error(where, 'WhatsApp message missing')
                    else:
                        wa_messages.add(message)
                        if node.get('data-wa') and not node.get('data-plan'):
                            service_messages[node['data-wa']].add(message)
                else:
                    local(href, page.file, where, fragment=True)
                if node.get('target') == '_blank' and 'noopener' not in node.get('rel', '').split():
                    error(where, 'new-tab link lacks rel=noopener')
            resources = []
            if tag in {'img', 'script', 'source', 'video', 'audio', 'iframe'} and node.get('src'):
                resources.append(node['src'])
            if tag == 'video' and node.get('poster'):
                resources.append(node['poster'])
            if tag == 'link' and set(node.get('rel', '').split()) & {'stylesheet', 'preload', 'icon', 'apple-touch-icon'} and node.get('href'):
                resources.append(node['href'])
            if node.get('srcset'):
                resources.extend(entry.strip().split()[0] for entry in node['srcset'].split(',') if entry.strip())
            for reference in resources:
                if reference.startswith(('data:', '#')):
                    continue
                if resolve(reference, page.file) is None:
                    error(where, f'external runtime resource: {reference}')
                else:
                    local(reference, page.file, where)
                    runtime_paths.add(resolve(reference, page.file)[0])
            if node.get('style'):
                for reference in re.findall(r'url\([\s\'\"]*([^\)\'\"\s]+)', node['style']):
                    if not reference.startswith(('data:', '#')) and resolve(reference, page.file) is None:
                        error(where, f'external inline CSS resource: {reference}')
                    else:
                        local(reference, page.file, where)
        for script in page.scripts:
            script_type = script['attrs'].get('type', '')
            if script_type not in {'application/ld+json', 'application/json'}:
                continue
            try:
                data = json.loads(script['text'])
                checked['json_blocks'] += 1
            except json.JSONDecodeError as exc:
                error(filename, f'invalid {script_type}: {exc}')
                continue
            if script_type == 'application/ld+json':
                def walk(value):
                    if isinstance(value, dict):
                        for key, child in value.items():
                            if key == 'telephone':
                                phone_schema.append(child)
                                if child not in {PHONE, INT_PHONE}:
                                    error(filename, f'JSON-LD telephone must be {INT_PHONE} or {PHONE}: {child}')
                            walk(child)
                    elif isinstance(value, list):
                        for child in value:
                            walk(child)
                walk(data)

    if not phone_schema:
        error('site', 'missing JSON-LD contact telephone')
    if not checked['telephone_links']:
        error('site', 'missing click-to-call link')
    if len(wa_messages) < 3:
        error('site', 'expected distinct WhatsApp messages for different services')
    message_owners = {}
    for service, texts in service_messages.items():
        for message in texts:
            if message in message_owners and message_owners[message] != service:
                error('site', f'same WhatsApp message reused for services {message_owners[message]} and {service}')
            message_owners[message] = service
    checked['distinct_whatsapp_messages'] = len(wa_messages)
    checked['jsonld_phone_entries'] = len(phone_schema)

    # CSS resource URLs and application code must not call remote APIs/CDNs.
    for file in sorted(runtime_paths):
        if not file.is_file() or file.suffix not in {'.css', '.js'}:
            continue
        text = file.read_text(encoding='utf-8-sig')
        where = str(file.relative_to(site))
        if file.suffix == '.css':
            for reference in re.findall(r'url\([\s\'\"]*([^\)\'\"\s]+)', text):
                if reference.startswith(('data:', '#')):
                    continue
                if resolve(reference, file) is None:
                    error(where, f'external CSS resource: {reference}')
                else:
                    local(reference, file, where)
            if re.search(r'@import\s+[\'\"]?https?:', text):
                error(where, 'external stylesheet import')
        else:
            for match in re.finditer(r'(?:fetch\s*\(|new\s+(?:WebSocket|EventSource)\s*\(|\.open\s*\(\s*[\'\"](?:GET|POST)[\'\"]\s*,)\s*[\'\"](https?://[^\'\"]+)', text):
                error(where, f'external data/API request: {match.group(1)}')

    # Validate every shipped image, including unreferenced images left in assets.
    image_paths.update(file for file in (site / 'assets').rglob('*') if file.is_file() and file.suffix.lower() in RASTER | {'.svg'})
    if Image is None:
        error('images', 'Pillow required to validate raster images')
    for file in sorted(image_paths):
        where = str(file.relative_to(site))
        try:
            if file.suffix.lower() == '.svg':
                root = ET.parse(file).getroot()
                if root.tag.rsplit('}', 1)[-1] != 'svg':
                    raise ValueError('root element is not svg')
                for element in root.iter():
                    for attr in ['href', '{http://www.w3.org/1999/xlink}href']:
                        reference = element.get(attr, '')
                        if reference and not reference.startswith(('#', 'data:')):
                            if resolve(reference, file) is None:
                                error(where, f'external SVG dependency: {reference}')
                            else:
                                local(reference, file, where)
            elif Image:
                with Image.open(file) as image:
                    if not all(image.size):
                        raise ValueError('empty dimensions')
                    image.verify()
            checked['valid_images'] += 1
        except Exception as exc:
            error(where, f'invalid image: {exc}')

    sitemap = site / 'sitemap.xml'
    expected_urls = {base if name == 'index.html' else urljoin(base, name) for name in pages}
    if not sitemap.is_file():
        error('sitemap.xml', 'missing sitemap')
    else:
        try:
            sitemap_root = ET.parse(sitemap).getroot()
            urls = [element.text.strip() for element in sitemap_root.iter() if element.tag.rsplit('}', 1)[-1] == 'loc' and element.text]
            if set(urls) != expected_urls:
                error('sitemap.xml', f'URL mismatch; missing={sorted(expected_urls-set(urls))}, extra={sorted(set(urls)-expected_urls)}')
            if len(urls) != len(set(urls)):
                error('sitemap.xml', 'duplicate URLs')
            checked['sitemap_urls'] = len(urls)
        except ET.ParseError as exc:
            error('sitemap.xml', f'invalid XML: {exc}')
    robots = site / 'robots.txt'
    if not robots.is_file():
        error('robots.txt', 'missing robots.txt')
    elif 'Sitemap: ' + urljoin(base, 'sitemap.xml') not in robots.read_text(encoding='utf-8-sig'):
        error('robots.txt', 'missing canonical sitemap declaration')
    return {'ok': not errors, 'site': str(site), 'canonical_base': base, 'checks': dict(checked), 'errors': errors, 'warnings': warnings,
            'limitations': ['Source and asset audit only; browser visual, responsive and native interaction behavior require separate testing.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', nargs='?', default=Path(__file__).resolve().parents[1])
    parser.add_argument('--canonical', default=DEFAULT_BASE)
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    result = audit(Path(args.site).resolve(), args.canonical)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(output + '\n', encoding='utf-8')
    try:
        print(output)
    except UnicodeEncodeError:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
