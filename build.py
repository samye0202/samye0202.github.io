"""Build a dependency-free static website; Python 3.9+."""
import html, json, posixpath, re, shutil
from pathlib import Path
from string import Template
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'
SITE=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
ENTRIES=json.loads((ROOT/'content/entries.json').read_text(encoding='utf-8'))
SECTIONS={x['id']:x for x in SITE['sections']}
BASE=SITE['base_url'].rstrip('/')
E=lambda x: html.escape(str(x),quote=True)
def validate():
    seen=set()
    for x in ENTRIES:
        assert x['section'] in ('works','thoughts','lab'), x
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',x['slug']),x
        key=(x['section'],x['slug']); assert key not in seen,key; seen.add(key)
        assert isinstance(x['body'],list) and all(isinstance(p,str) for p in x['body'])
        assert isinstance(x['published'],bool)
validate()
def link(path,target):
    return E(posixpath.relpath(target,posixpath.dirname(path) or '.'))
def canonical(path):
    return BASE+'/'+path.removesuffix('index.html')
def layout(path,title,description,body,active='',noindex=False):
    href=lambda target: '/'+target if path=='404.html' else link(path,target)
    nav=''.join(f'<a href="{href(s["id"]+"/index.html")}"'+(' aria-current="page"' if active==s['id'] else '')+f'>{E(s["name"])}</a>' for s in SITE['sections'])
    social = (f'<a class="social-link" href="{E(SITE["xiaohongshu_url"])}" '
              'aria-label="访问我的小红书主页" title="小红书">'
              f'<img src="{href("assets/xiaohongshu.svg")}" width="32" height="32" alt=""></a>')
    section_style = ''
    if path == 'about/index.html':
        section_style = f'<link rel="stylesheet" href="{href("assets/about/profile.css")}">'
    full=SITE['name'] if not title else title+' | '+SITE['name']
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><meta name="description" content="{E(description)}"><title>{E(full)}</title><link rel="canonical" href="{E(canonical(path))}"><meta property="og:title" content="{E(full)}"><meta property="og:description" content="{E(description)}"><meta property="og:url" content="{E(canonical(path))}"><meta property="og:type" content="website">{'<meta name="robots" content="noindex,follow">' if noindex else ''}<link rel="icon" href="{href('assets/favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{href('assets/style.css')}">{section_style}</head><body><div class="wrap"><a class="skip" href="#main">跳到正文</a><header class="mast" id="top"><a class="wordmark" href="{href('index.html')}" aria-label="返回首页">{E(SITE['display_name'])}</a><nav class="nav" aria-label="主导航">{nav}</nav><div class="edition">Personal journal / {E(SITE['year'])}</div></header><main id="main" tabindex="-1">{body}</main><footer class="foot"><span>© {E(SITE['year'])} {E(SITE['author'])} · {E(SITE['display_name'])}</span>{social}<a href="{href('index.html')}">首页</a><a href="#top">回到顶部 ↑</a></footer></div></body></html>'''
def write(path,content):
    target=OUT/path; target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding='utf-8')
def entry_path(x):return f'{x["section"]}/{x["slug"]}/index.html'
def item(x,path,featured=False):
    href=link(path,entry_path(x)); title=E(x['title']); tag=E(x['tag']); summary=E(x['summary'])
    if featured:
        art=(ROOT/'src/ota-art.svg').read_text(encoding='utf-8')
        return f'<div class="worklead"><div class="art">{art}</div><a href="{href}"><div class="tag">{tag}</div><h3>{title} ↗</h3><p>{summary}</p></a></div>'
    return f'<article class="item"><a href="{href}"><span class="tag">{tag}</span><h3>{title}</h3><p>{summary}</p></a></article>'
def header(s):
    return f'<header class="pagehead"><div class="eyebrow">{E(s["kicker"])}</div><h1>{E(s["name"])}<span>{E(s["en"])}</span></h1><p>{E(s["description"])}</p></header>'
about='<p class="aboutcopy">Hi, I’m '+E(SITE['author'])+'.<small>关注产品、心理学、用户体验与人工智能。<br>在这里记录思考、分享作品，并尝试把想法变成现实。</small></p>'
# A clean build of the generated output. No source files are removed.
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir(); (OUT/'assets').mkdir()
shutil.copytree(ROOT/'src/about', OUT/'assets/about')
shutil.copy(ROOT/'src/xiaohongshu.svg', OUT/'assets/xiaohongshu.svg')
shutil.copy(ROOT/'src/style.css',OUT/'assets/style.css')
write('assets/favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="8" fill="#f5f3ed"/><path d="M32 32 C5 23 20 4 40 14 C62 25 44 55 20 45 C4 37 7 18 14 11 M32 32 C48 43 55 17 59 8" fill="none" stroke="#56654f" stroke-width="2"/><circle cx="32" cy="32" r="3" fill="#56654f"/></svg>')
hero=(ROOT/'src/hero.html').read_text(encoding='utf-8')
# Keep the reviewed illustration; allow central site text to be changed.
hero=re.sub(r'<p>.*?</p>',lambda _:f'<p>{E(SITE["description"])}</p>',hero,count=1,flags=re.S)
parts=[]
for sid,s in SECTIONS.items():
    path='index.html'; target=link(path,sid+'/index.html'); body=about+f'<div class="item"><a href="{target}"><span class="tag">关于这个空间</span><h3>更多关于我</h3></a></div>' if sid=='about' else ''.join(item(x,path,x.get('featured',False)) for x in ENTRIES if x['section']==sid)
    parts.append(f'<section class="section" id="{sid}"><div class="sectionhead"><h2>{E(s["name"])} <span>{E(s["en"])}</span></h2><a href="{target}">查看全部 ↗</a></div>{body}</section>')
write('index.html',layout('index.html','',SITE['description'],hero+'<div class="sections">'+''.join(parts)+'</div>'))
indexable=['index.html']
for sid,s in SECTIONS.items():
    path=sid+'/index.html'
    if sid=='about':
        profile = json.loads((ROOT/'content/about.json').read_text(encoding='utf-8'))
        template = Template((ROOT/'src/about.html').read_text(encoding='utf-8'))
        body = template.substitute({key: E(value) for key, value in profile.items()},
                                   name=E(SITE['name']), display_name=E(SITE['display_name']))
    else:
        items = ''.join(item(x,path,x.get('featured',False)) for x in ENTRIES if x['section']==sid) or '<p>内容待更新。</p>'
        body = header(s) + '<div class="pagebody">' + items + '</div>'
    write(path,layout(path,s['name'],s['description'],body,sid))
    indexable.append(path)
for x in ENTRIES:
    path=entry_path(x); s=SECTIONS[x['section']];back=link(path,x['section']+'/index.html')
    resources = ''.join(
        f'<p><a href="{E(resource["url"])}">{E(resource["label"])}</a></p>'
        for resource in x.get('links', [])
    )
    body=f'<header class="pagehead"><a class="backlink" href="{back}">← {E(s["name"])}</a><div class="eyebrow">{E(x["tag"])}</div><h1>{E(x["title"])}</h1><p>{E(x["summary"])}</p></header><article class="pagebody article"><div class="status">{E(x["status"])}</div>'+''.join(f'<p>{E(p)}</p>' for p in x['body'])+resources+'</article>'
    write(path,layout(path,x['title'],x['summary'],body,x['section'],not x['published']))
    if x['published']:indexable.append(path)
write('404.html',layout('404.html','页面未找到','页面未找到','<header class="pagehead"><div class="eyebrow">404</div><h1>未找到这一页。</h1><p>这个地址可能已更改。</p><a class="backlink" href="/">返回首页 →</a></header>',noindex=True))
write('.nojekyll','')
write('robots.txt',f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{E(canonical(p))}</loc></url>\n' for p in indexable)+'</urlset>\n')
print(f'Built {len(list(OUT.rglob("*.html")))} HTML pages in {OUT}')
