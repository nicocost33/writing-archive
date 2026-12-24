#!/usr/bin/env python3
"""Regenerate README.md, articles.html and index.html from articles.json."""
import json,re,html,collections,pathlib
P=pathlib.Path(__file__).resolve().parent
DATA=json.loads((P/'articles.json').read_text(encoding='utf-8'))
original=(P/'index_template.html').read_text(encoding='utf-8')
# Keep the original interactive design and replace its embedded data from the shared source.
js=json.dumps(DATA,ensure_ascii=False,indent=2)
interactive=re.sub(r'const ARTICLES = \[.*?\n\s*\];',lambda m:'const ARTICLES = '+js+';',original,count=1,flags=re.S)
interactive=interactive.replace('href="https://github.com" target="_blank"','href="https://github.com/nicocost33/writing-archive/blob/main/README.md" target="_blank"')
interactive=interactive.replace('<main class="uniform-list" id="articleList"></main>','<p><a href="articles.html">Complete static article list (no JavaScript required)</a></p>\n      <main class="uniform-list" id="articleList"></main>')
(P/'index.html').write_text(interactive,encoding='utf-8')
readme=(P/'README_intro.md').read_text(encoding='utf-8').rstrip()
readme=readme.replace('**379 works**',f'**{len(DATA)} works**')
readme+='\n\n### Complete Article Archive\n\nEvery entry below links directly to the original publication. The same records power the [interactive index](https://nicocost33.github.io/writing-archive/) and the [static HTML index](https://nicocost33.github.io/writing-archive/articles.html).\n'
order=['Evolution of Consciousness','Systemic Critique','Personal Essays','On Writing','Fiction','Satire','Poems']
groups=collections.defaultdict(lambda:collections.defaultdict(list))
for a in DATA: groups[a['cat']][a['subcat']].append(a)
for cat in order:
 readme+=f'\n#### {cat} ({sum(map(len,groups[cat].values()))})\n'
 for sub,items in sorted(groups[cat].items(),key=lambda x:x[0].casefold()):
  if sub: readme+=f'\n##### {sub}\n'
  for a in sorted(items,key=lambda x:(x['title'].casefold(),x['date'])):
   title=a['title'].replace('\\','\\\\').replace('[','\\[').replace(']','\\]')
   readme+=f"- [{title}]({a['url']}) | {a['date']} | {a['platform']}\n"
readme+='\n---\n\n_© Nico Cost — All rights reserved._\n'
# Avoid duplicated copyright from original intro.
readme=readme.replace('_© Nico Cost — All rights reserved._\n\n### Complete Article Archive','### Complete Article Archive')
(P/'README_COMPLETE.md').write_text(readme,encoding='utf-8')
style='''body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;line-height:1.6;background:#f8f9fa;color:#1a1d20;margin:0}main{max-width:1000px;margin:auto;padding:2rem 1.2rem}header{background:#fff;padding:1.4rem;border:1px solid #e2e6ec;border-radius:12px}nav a{margin-right:1rem}section{margin:2rem 0}h2{border-bottom:2px solid #dbeafe;padding-bottom:.4rem}h3{margin-top:1.5rem}li{padding:.3rem 0}a{color:#1d4ed8}small{color:#5f6672}a:focus-visible{outline:3px solid #1d4ed8;outline-offset:2px}@media(max-width:600px){main{padding:1rem}}'''
parts=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nico Cost | Complete Article Archive</title><meta name="description" content="Complete static index of Nico Cost articles with direct links, dates, categories and publication platforms."><link rel="canonical" href="https://nicocost33.github.io/writing-archive/articles.html"><style>'+style+'</style></head><body><main><header><h1>Nico Cost — Complete Article Archive</h1><p>Essays, reflections, fiction, satire and poems. All '+str(len(DATA))+' entries are available below as ordinary HTML links, without JavaScript.</p><nav><a href="index.html">Interactive archive</a><a href="https://github.com/nicocost33/writing-archive">GitHub repository</a></nav></header><nav aria-label="Jump to category"><h2>Categories</h2><ul>']
for i,cat in enumerate(order):parts.append(f'<li><a href="#cat-{i}">{html.escape(cat)}</a></li>')
parts.append('</ul></nav>')
for i,cat in enumerate(order):
 parts.append(f'<section id="cat-{i}"><h2>{html.escape(cat)}</h2>')
 for sub,items in sorted(groups[cat].items(),key=lambda x:x[0].casefold()):
  if sub:parts.append(f'<h3>{html.escape(sub)}</h3>')
  parts.append('<ul>')
  for a in sorted(items,key=lambda x:(x['title'].casefold(),x['date'])):
   parts.append(f'<li><a href="{html.escape(a["url"],quote=True)}">{html.escape(a["title"])}</a> <small>({html.escape(a["date"])} · {html.escape(a["platform"])})</small></li>')
  parts.append('</ul>')
 parts.append('</section>')
parts.append('<footer><p>© Nico Cost — All rights reserved.</p></footer></main></body></html>')
(P/'articles.html').write_text('\n'.join(parts),encoding='utf-8')
print('Generated',len(DATA),'entries; category counts:',{k:sum(map(len,groups[k].values())) for k in order})
