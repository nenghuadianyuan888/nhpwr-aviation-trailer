# -*- coding: utf-8 -*-
"""站点 SEO / GEO / AI 自检：title/desc、canonical、H1、banner、客服飘窗、页脚索引、JSON-LD、内链、sitemap、llms/ai-index"""
import os, re, sys, json, glob, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, ROOT)
from sitecfg import SITE  # noqa

DOMAIN = "https://" + SITE["domain"]
errors, warns, titles, descs = [], [], {}, {}


def read(f):
    return open(f, encoding="utf-8", errors="ignore").read()


def rel(p):
    return os.path.relpath(p, DOCS)


pages = sorted(glob.glob(os.path.join(DOCS, "**", "*.html"), recursive=True))
html_set = {rel(p).replace(os.sep, "/") for p in pages}

for f in pages:
    s = read(f)
    r = rel(f)
    is_en = r.startswith("en/") or '<html lang="en"' in s[:400]
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    title = html.unescape(m.group(1).strip()) if m else ""
    m = re.search(r'<meta name="description" content="(.*?)"', s)
    desc = html.unescape(m.group(1)) if m else ""
    if not title:
        errors.append(f"{r}: 缺少 title")
    else:
        titles.setdefault(title, []).append(r)
        if len(title) > (80 if is_en else 66):
            warns.append(f"{r}: title 过长 {len(title)}")
    if not desc:
        errors.append(f"{r}: 缺少 description")
    else:
        descs.setdefault(desc, []).append(r)
        if len(desc) < 50:
            warns.append(f"{r}: description 过短 {len(desc)}")
    if 'rel="canonical"' not in s:
        errors.append(f"{r}: 缺少 canonical")
    if not re.search(r"<h1[\s>]", s):
        errors.append(f"{r}: 缺少 H1")
    if r != "404.html" and 'page-hero' not in s and 'class="hero"' not in s:
        errors.append(f"{r}: 缺少 banner 区")
    if 'id="floatbar"' not in s or 'fb-qr' not in s:
        errors.append(f"{r}: 缺少客服飘窗")
    if 'llms.txt' not in s or 'ai-index.json' not in s:
        errors.append(f"{r}: 页脚缺少 AI/GEO 索引链接")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(block)
        except Exception as e:
            errors.append(f"{r}: JSON-LD 解析失败 {e}")
    for img in re.findall(r'<img[^>]+src="([^"]+)"', s):
        if img.startswith("http"):
            continue
        p = img.split("?")[0]
        t = os.path.join(DOCS, p.lstrip("/")) if p.startswith("/") else os.path.join(os.path.dirname(f), p)
        if not os.path.exists(os.path.normpath(t)):
            errors.append(f"{r}: 图片缺失 {img}")

for t, rs in titles.items():
    if len(rs) > 1:
        warns.append("title 重复: " + t[:34] + " -> " + ", ".join(rs[:4]))
for d, rs in descs.items():
    if len(rs) > 1:
        warns.append("description 重复: " + d[:34] + " -> " + ", ".join(rs[:4]))

link_re = re.compile(r'href="([^"#?]+)')
for f in pages:
    r = rel(f)
    for href in link_re.findall(read(f)):
        if href.startswith(("http", "mailto:", "tel:", "javascript:", "//")):
            continue
        p = href.split("#")[0]
        if not p:
            continue
        t = os.path.join(DOCS, p.lstrip("/")) if p.startswith("/") else os.path.join(os.path.dirname(f), p)
        t = os.path.normpath(t)
        if os.path.isdir(t):
            t = os.path.join(t, "index.html")
        if not os.path.exists(t):
            errors.append(f"{r}: 内链失效 {href}")
        elif t.endswith(".html") and os.path.relpath(t, DOCS).replace(os.sep, "/") not in html_set:
            errors.append(f"{r}: 内链不在页面集 {href}")

sm = read(os.path.join(DOCS, "sitemap.xml"))
locs = set()
if "<sitemapindex" in sm:
    for su in re.findall(r"<loc>(.*?)</loc>", sm):
        fn = su[len(DOMAIN):].lstrip("/")
        fp = os.path.join(DOCS, fn)
        if not os.path.exists(fp):
            errors.append("sitemap 分片缺失: " + fn)
            continue
        locs |= set(re.findall(r"<loc>(.*?)</loc>", read(fp)))
else:
    locs = set(re.findall(r"<loc>(.*?)</loc>", sm))
for u in locs:
    p = u[len(DOMAIN):].lstrip("/") or "index.html"
    if p.endswith("/"):
        p = p + "index.html"
    if p != "index.html" and p not in html_set:
        errors.append("sitemap 指向不存在的页面: " + u)
for h in html_set:
    if h == "404.html":
        continue
    u = f"{DOMAIN}/" + ("" if h == "index.html" else h)
    if u not in locs and (h != "en/index.html" and f"{DOMAIN}/en/" not in locs):
        warns.append("页面未进 sitemap: " + h)

for name in ("robots.txt", "llms.txt", "ai-index.json", "rss.xml", "CNAME"):
    fp = os.path.join(DOCS, name)
    if not os.path.exists(fp) or os.path.getsize(fp) < 8:
        errors.append("缺少索引文件: " + name)
ai = json.load(open(os.path.join(DOCS, "ai-index.json"), encoding="utf-8"))
ai_pages = list(ai.get("pages", []))
for sh in ai.get("shards", []):
    fp = os.path.join(DOCS, sh["file"])
    if not os.path.exists(fp):
        errors.append("ai-index 分片缺失: " + sh["file"])
        continue
    try:
        ai_pages += json.load(open(fp, encoding="utf-8")).get("pages", [])
    except Exception as e:
        errors.append("ai-index 分片解析失败 %s %s" % (sh["file"], e))
if ai.get("total") and len(ai_pages) != ai["total"]:
    warns.append("ai-index 覆盖数量 %d 与 total %d 不一致" % (len(ai_pages), ai["total"]))
for pg in ai_pages:
    p = pg["url"][len(DOMAIN):].lstrip("/") or "index.html"
    if p.endswith("/"):
        p = p + "index.html"
    if p not in html_set:
        errors.append("ai-index 指向不存在的页面: " + pg["url"])

print(f"页面总数: {len(html_set)}   sitemap: {len(locs)}   title: {len(titles)}   desc: {len(descs)}")
print(f"硬错误: {len(errors)}   警告: {len(warns)}")
for x in errors[:60]:
    print("  ERROR", x)
for x in warns[:40]:
    print("  WARN ", x)
sys.exit(1 if errors else 0)
