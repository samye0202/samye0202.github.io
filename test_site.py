"""Verify generated internal links and metadata using only stdlib."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent/'docs'
class Check(HTMLParser):
    def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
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
        if dest.is_dir():dest=dest/'index.html'
        assert dest.exists(),(p,href)
        if u.fragment and dest in parsed:assert u.fragment in parsed[dest].ids,(p,href)
ET.parse(ROOT/'sitemap.xml')
print(f'PASS: {len(pages)} pages, internal links, headings, sitemap XML')
