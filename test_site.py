"""Verify generated internal links and metadata using only stdlib."""
import json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent/'docs'
class Check(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0;self.canonicals=[];self.meta={};self.titles=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='canonical':self.canonicals.append(a['href'])
        if tag=='meta':self.meta[a.get('name') or a.get('property')]=a.get('content')
        if tag=='title':self.titles+=1
        if tag=='h1':self.headings+=1
        if 'id' in a:self.ids.add(a['id'])
        for k in ('href','src'):
            if k in a:self.links.append(a[k])
pages=list(ROOT.rglob('*.html'))
parsed={}
for p in pages:
    c=Check();c.feed(p.read_text(encoding='utf-8'));parsed[p.resolve()]=c
    assert c.headings==1,(p,'h1 count',c.headings)
for p,c in parsed.items():
    for href in c.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        dest=(p.parent/unquote(u.path)).resolve() if u.path else p
        if u.path.startswith('/'):dest=ROOT/unquote(u.path).lstrip('/')
        if dest.is_dir():dest=dest/'index.html'
        assert dest.exists(),(p,href)
        if u.fragment and dest in parsed:assert u.fragment in parsed[dest].ids,(p,href)
content = ROOT.parent / 'content'
site = json.loads((content / 'site.json').read_text())
entries = json.loads((content / 'entries.json').read_text())
base = site['base_url'].rstrip('/')
public = {'index.html'} | {section['id'] + '/index.html' for section in site['sections']}
details = {f"{e['section']}/{e['slug']}/index.html": e['published'] for e in entries}
public.update(path for path, published in details.items() if published)
assert {p.relative_to(ROOT).as_posix() for p in parsed} == public | set(details) | {'404.html'}
for page, check in parsed.items():
    path = page.relative_to(ROOT).as_posix()
    url = base + '/' + path.removesuffix('index.html')
    assert check.canonicals == [url] and check.meta['og:url'] == url, path
    assert check.titles == 1 and check.meta['description'] and check.meta['og:title'], path
    assert ('noindex' in check.meta.get('robots', '')) == (path not in public), path

locations = ET.parse(ROOT / 'sitemap.xml').findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
assert sorted(loc.text for loc in locations) == sorted(base + '/' + p.removesuffix('index.html') for p in public)
assert (ROOT / 'robots.txt').read_text().split() == ['User-agent:', '*', 'Allow:', '/', 'Sitemap:', base + '/sitemap.xml']
print(f'PASS: {len(parsed)} pages, links, headings, metadata, robots.txt and {len(public)} sitemap URLs')
