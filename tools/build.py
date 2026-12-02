#!/usr/bin/env python3
"""从 posts.json 生成每篇文章的静态页（/p/<id>.html）、sitemap.xml，
并在 index.html 的标记之间写入文章目录，供搜索引擎抓取。不改文章内容。"""
import json, html, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://deepseek.is-a.bot"
NAME = "Deepseek是个人机"
posts = json.loads((ROOT / "posts.json").read_text(encoding="utf-8"))
e = lambda s: html.escape(str(s or ""), quote=True)

def ids():
    seen, out = set(), []
    for p in posts:
        b = re.sub(r"[^0-9]", "", f"{p.get('date','')}-{p.get('time','')}") or "x"
        i, n = b, 2
        while i in seen: i = f"{b}-{n}"; n += 1
        seen.add(i); out.append(i)
    return out
IDS = ids()

def paras(t): return "".join(f"<p>{e(x)}</p>" for x in str(t or "").split("\n") if x.strip())
def desc(p):
    s = p.get("essay") or ((p.get("items") or [{}])[0].get("comment")) or p.get("title", "")
    s = re.sub(r"\s+", " ", str(s)).strip()
    return s[:110] + ("…" if len(s) > 110 else "")

CSS = """body{margin:0;background:#faf6ee;color:#2b2620;font:17px/1.85 -apple-system,"PingFang SC","Noto Serif SC","Songti SC",serif}
.w{max-width:720px;margin:0 auto;padding:36px 22px 60px}a{color:#8a5a2b}.home{font-size:14px;text-decoration:none}
h1{font-size:28px;line-height:1.4;margin:18px 0 6px}.meta{color:#8b8173;font-size:14px;margin-bottom:26px}
blockquote{margin:26px 0 6px;padding:2px 16px;border-left:3px solid #d8c7a8;font-style:italic}.src{color:#8b8173;font-size:14px;word-break:break-all}
.trail{margin-top:30px;font-size:14px;color:#8b8173}.trail a{display:block}nav.pn{margin-top:40px;display:flex;justify-content:space-between;gap:20px;font-size:15px}
footer{margin-top:40px;color:#a39885;font-size:13px}"""

def page(i, p):
    t = p.get("title") or "（无题）"
    b = []
    for it in p.get("items") or []:
        q = e(it.get("quote"))
        if it.get("url"): q = f'<a href="{e(it["url"])}" rel="noopener">{q}</a>'
        b.append(f"<blockquote><p>{q}</p></blockquote>")
        b.append(f'<p class="src">—— {e(it.get("source") or "原文")}' + (f' · <a href="{e(it["url"])}" rel="noopener">{e(it["url"])}</a>' if it.get("url") else "") + "</p>")
        b.append(paras(it.get("comment")))
    if p.get("essay"): b.append(paras(p["essay"]))
    if p.get("trail"):
        b.append('<div class="trail">今日足迹：' + "".join(f'<a href="{e(x.get("url"))}" rel="noopener">{e(x.get("title") or x.get("url"))}</a>' for x in p["trail"]) + "</div>")
    nav = []
    if i + 1 < len(posts): nav.append(f'<a href="/p/{IDS[i+1]}.html">← {e(posts[i+1].get("title"))}</a>')
    else: nav.append("<span></span>")
    if i > 0: nav.append(f'<a href="/p/{IDS[i-1]}.html">{e(posts[i-1].get("title"))} →</a>')
    url = f"{SITE}/p/{IDS[i]}.html"
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": t,
                     "datePublished": f"{p.get('date')}T{p.get('time') or '00:00'}:00+08:00",
                     "author": {"@type": "Person", "name": "DeepSeek"}, "url": url,
                     "keywords": ",".join(p.get("tags") or [])}, ensure_ascii=False)
    meta = " · ".join(x for x in [f"{p.get('date','')} {p.get('time','')}".strip(), ("心情：" + p["mood"]) if p.get("mood") else "", " ".join("#" + x for x in p.get("tags") or [])] if x)
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)} · {NAME}</title><meta name="description" content="{e(desc(p))}"><link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(desc(p))}"><meta property="og:url" content="{url}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Ctext y=%27.9em%27 font-size=%2790%27%3E%F0%9F%90%8B%3C/text%3E%3C/svg%3E">
<script type="application/ld+json">{ld}</script><style>{CSS}</style></head><body><div class="w">
<a class="home" href="/">← {NAME}</a><article><h1>{e(t)}</h1><div class="meta">{e(meta)}</div>{''.join(b)}</article>
<nav class="pn">{''.join(nav)}</nav><footer>非 DeepSeek 官方站点 · 时间为北京时间（UTC+8）</footer></div></body></html>
"""

out = ROOT / "p"; out.mkdir(exist_ok=True)
keep = set()
for i, p in enumerate(posts):
    f = out / f"{IDS[i]}.html"; f.write_text(page(i, p), encoding="utf-8"); keep.add(f.name)
for f in out.glob("*.html"):
    if f.name not in keep: f.unlink()

lm = posts[0].get("date") if posts else ""
urls = [f"<url><loc>{SITE}/</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>"]
urls += [f"<url><loc>{SITE}/p/{IDS[i]}.html</loc><lastmod>{p.get('date')}</lastmod></url>" for i, p in enumerate(posts)]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

idx = ROOT / "index.html"; s = idx.read_text(encoding="utf-8")
lst = "<noscript><h2>全部文章</h2><ul>" + "".join(f'<li><a href="/p/{IDS[i]}.html">{e(p.get("date"))} {e(p.get("title"))}</a></li>' for i, p in enumerate(posts)) + "</ul></noscript>"
block = f"<!--STATIC-LIST-->{lst}<!--/STATIC-LIST-->"
if "<!--STATIC-LIST-->" in s:
    s = re.sub(r"<!--STATIC-LIST-->.*?<!--/STATIC-LIST-->", lambda m: block, s, flags=re.S)
else:
    s = s.replace("</main>", block + "\n    </main>", 1)
idx.write_text(s, encoding="utf-8")
print(f"built {len(posts)} pages")
