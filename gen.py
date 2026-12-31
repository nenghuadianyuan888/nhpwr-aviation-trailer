# -*- coding: utf-8 -*-
"""航空电源站群静态站生成器（szwinline 观感模板：蓝白企业站 + 大 banner + 产品卡片 + 新闻 + 客服飘窗）
用法: cd <site_dir> && python3 gen.py  -> 输出 docs/
站点数据来自同目录 site.py: SITE, COMPANY
"""
import os, sys, json, html, shutil, datetime, hashlib, gzip

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from sitecfg import SITE, COMPANY  # noqa

DOCS = os.path.join(ROOT, "docs")
DOMAIN = "https://" + SITE["domain"]
TODAY = datetime.date.today().isoformat()
EN = SITE.get("lang") == "en"
EP = "" if EN else "/en"   # 英文站点根路径前缀

# ---------------------------------------------------------------- 新闻数据（原稿 + 每日增量 + 2 万篇扩词归档）
def _news_dict(x, bulk=False):
    if isinstance(x, dict):
        d = dict(x)
        d["date"] = str(d.get("date") or "2026-01-01")
        d.setdefault("md", d["date"][5:])
        d.setdefault("body", [["", [d.get("desc", "")] + list(SITE.get("about", []))]])
        d.setdefault("cat", "")
        d.setdefault("catkey", "")
        d["bulk"] = bool(bulk)
        return d
    slug, dt, tt, sm = x[:4]
    return dict(slug=slug, date="2026-" + str(dt), md=str(dt), title=tt, desc=sm, kw="",
                cat="", catkey="", img=SITE["cats"][2]["img"] if len(SITE["cats"]) > 2 else SITE["cats"][0]["img"],
                body=[["", [sm] + list(SITE.get("about", []))]], bulk=False)


def _load_news():
    out = []
    for x in (SITE.get("news") or []):
        out.append(_news_dict(x))
    ex = os.path.join(ROOT, "tools", "extra_news.json")
    if os.path.exists(ex):
        try:
            for x in json.load(open(ex, encoding="utf-8")):
                out.append(_news_dict(x))
        except Exception as e:
            print("extra news load fail:", e)
    bd = os.path.join(ROOT, "tools", "archive")
    if os.path.isdir(bd):
        for fn in sorted(os.listdir(bd)):
            if fn.startswith("news-") and fn.endswith(".json.gz"):
                try:
                    with gzip.open(os.path.join(bd, fn), "rt", encoding="utf-8") as f:
                        for x in json.load(f):
                            out.append(_news_dict(x, bulk=True))
                except Exception as e:
                    print("archive load fail:", fn, e)
    out.sort(key=lambda n: (n.get("date") or "2026-01-01"), reverse=True)
    return out


NEWS = _load_news()

# ----------------------------------------------------------------- 工具
def esc(s):
    return html.escape(str(s), quote=True)


PAGES = []  # (path, title, desc, lastmod, kind)


def _is_en(path):
    return bool(EN) or path.startswith("/en/")


def _cjk(s):
    return any("\u4e00" <= ch <= "\u9fff" for ch in s)


ZH_TAIL = " 济南能华航空电源厂家提供选型、报价与按机型定制。"
EN_TAIL = " Nenghua Aviation Power is an aviation ground power manufacturer in Jinan, China."
ITEM_KINDS = ("category", "product", "solution", "scene", "tech_item", "news_item")


def norm_desc(path, title, desc, kind):
    """SEO：每页唯一 description；英文页只用英文；长度 80–158 字符。"""
    en = _is_en(path)
    d = (desc or "").strip()
    if kind == "products":
        d = ("Nenghua aviation ground power products: %s. Custom voltage, power, connector and cable per aircraft type." % ", ".join(c["en"] for c in SITE["cats"])) if en else \
            ("%s产品中心：%s，覆盖 1.5kW–200kW，按机型定制电压、功率与接口，支持选型报价。" % (SITE["brand"], "、".join(c["zh"] for c in SITE["cats"])))
    elif kind == "solutions":
        d = ("Aviation ground power solutions: %s. From hangar to flight-test stations." % ", ".join(s[2] for s in SITE["solutions"])) if en else \
            ("%s解决方案：%s，从机库到试飞工位的地面供电与测试配电。" % (SITE["brand"], "、".join(s[1] for s in SITE["solutions"])))
    elif kind == "scenes_list":
        d = ("Aviation ground power application scenarios: %s." % ", ".join(s[2] for s in SITE["scenes"])) if en else \
            ("%s应用场景：%s。" % (SITE["brand"], "、".join(s[1] for s in SITE["scenes"])))
    elif kind == "tech_list":
        d = "Technical guides on aviation ground power unit selection, 270V/540V HVDC, 400Hz GPU, cable voltage drop and ripple." if en else \
            ("%s技术资讯：航空地面电源选型、270V/540V 航空高压直流、400Hz 中频电源、电缆压降与纹波等技术文章。" % SITE["brand"])
    elif kind == "news_list":
        d = "News and project deliveries of Nenghua Aviation Power: aviation ground power units, hangar distribution and battery chargers." if en else \
            ("%s新闻中心：航空地面电源交付动态、机库配电项目、航空蓄电池充电机与行业资讯。" % SITE["brand"])
    elif kind == "about":
        d = ("About %s (%s): aviation ground power manufacturer in Jinan, China. 28V/28.5V DC, 270V/540V HVDC, 400Hz GPU and military start power." % (SITE["brand_en"], COMPANY["en"])) if en else \
            ("关于%s：%s位于%s，专注航空地面电源研发制造，提供 28V/270V/540V 航空直流电源、400Hz 中频电源与军用启动电源。" % (SITE["brand"], COMPANY["name"], COMPANY["addr"]))
    elif kind == "contact":
        d = ("Contact %s: phone %s, mobile/WeChat %s, email %s, %s." % (SITE["brand_en"], COMPANY["tel"], COMPANY["mobile"], COMPANY["email"], COMPANY["addr_en"])) if en else \
            ("联系%s：电话 %s，手机/微信 %s，邮箱 %s，地址 %s。" % (SITE["brand"], COMPANY["tel"], COMPANY["mobile"], COMPANY["email"], COMPANY["addr"]))
    elif kind == "faq":
        d = "FAQ about aviation ground power units: selection, 28V vs 28.5V, 400Hz GPU, battery charging and hangar power distribution." if en else \
            ("%s常见问题：航空地面电源选型、28V/28.5V 区别、400Hz 中频电源、航空蓄电池充电与机库配电配套解答。" % SITE["brand"])
    elif kind == "404":
        d = "Page not found (404). Browse Nenghua aviation ground power units (28V DC, 115V 400Hz, 270V/540V HVDC) and solutions." if en else \
            ("页面未找到（404）—%s航空地面电源产品、解决方案与技术资讯，请返回首页继续浏览。" % SITE["brand"])
    if en and _cjk(d):
        d = "%s - aviation ground power units (28V DC, 115V 400Hz, 270V/540V HVDC) by Nenghua Aviation Power, Jinan, China." % title
    if kind in ITEM_KINDS and title and title not in d:
        sep = ": " if en else "："
        d = ("%s%s%s" % (title, sep, d)) if d else title
    if kind == "home" and not en:
        pass
    while len(d) < 80:
        d = d.rstrip("。. ；;，, ") + (EN_TAIL if en else ZH_TAIL)
    if len(d) > 158:
        d = d[:155].rstrip("，,、;；: ") + ("..." if en else "…")
    return d


def add_page(path, title, desc, kind="page"):
    PAGES.append(dict(path=path, title=title, desc=norm_desc(path, title, desc, kind), kind=kind, lastmod=TODAY))


def w(path, text):
    fp = os.path.join(DOCS, path.lstrip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(text)


# ----------------------------------------------------------------- 模板
EN_MIRROR = {"/": "/en/", "/products.html": "/en/products.html", "/solutions.html": "/en/solutions.html",
             "/about.html": "/en/about.html", "/contact.html": "/en/contact.html"}


def _hreflang(path, en):
    """中英双语页互相声明 hreflang + x-default；纯英文站（EN）不输出。"""
    if EN:
        return ""
    if en:
        zh = "/" if path == "/en/" else path[3:]
        if zh not in EN_MIRROR and not zh.startswith(("/category/", "/product/", "/solution/")):
            return ""
        return ('<link rel="alternate" hreflang="zh-CN" href="%s"><link rel="alternate" hreflang="en" href="%s">'
                '<link rel="alternate" hreflang="x-default" href="%s">') % (DOMAIN + zh, DOMAIN + path, DOMAIN + zh)
    enp = EN_MIRROR.get(path) or ("/en" + path if path.startswith(("/category/", "/product/", "/solution/")) else None)
    if not enp:
        return ""
    return ('<link rel="alternate" hreflang="zh-CN" href="%s"><link rel="alternate" hreflang="en" href="%s">'
            '<link rel="alternate" hreflang="x-default" href="%s">') % (DOMAIN + path, DOMAIN + enp, DOMAIN + path)


def kind_of(path):
    p = path[3:] if path.startswith("/en/") else path
    m = {"/": "home", "/products.html": "products", "/solutions.html": "solutions", "/scenes.html": "scenes_list",
         "/tech.html": "tech_list", "/news.html": "news_list", "/about.html": "about", "/contact.html": "contact",
         "/faq.html": "faq", "/404.html": "404"}
    if p in m:
        return m[p]
    if p.startswith("/news/page/"):
        return "news_page"
    for pre, k in (("/category/", "category"), ("/product/", "product"), ("/solution/", "solution"),
                   ("/scene/", "scene"), ("/tech/", "tech_item"), ("/news/", "news_item")):
        if p.startswith(pre):
            return k
    return "page"


def head(title, desc, kw, path, alt=None, lang=None, ld=None, kind=None):
    en = (lang == "en") or EN or path.startswith("/en/")
    lang = "en" if en else "zh-CN"
    desc = norm_desc(path, title, desc, kind or kind_of(path))
    canonical = DOMAIN + path
    lds = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False)
                  for x in (ld or []))
    hre = _hreflang(path, en)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(kw)}">
<link rel="canonical" href="{canonical}">
{hre}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE['brand_en'] if en else SITE['brand'])}">
<meta property="og:locale" content="{"en_US" if en else "zh_CN"}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{DOMAIN}/assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="theme-color" content="{SITE['accent']}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
{lds}
</head>
<body>
"""


def topbar(base, en=False):
    if en:
        return f"""<div class="topbar"><div class="container tb-in">
<span>Aviation Ground Power Units · 28V DC · 115V 400Hz · 270V/540V HVDC</span>
<span class="tb-r"><a href="tel:+8618766446695">+86 187 6644 6695</a><a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></span>
</div></div>"""
    return f"""<div class="topbar"><div class="container tb-in">
<span>{COMPANY['name']} · 航空地面电源 / 中频电源 / 军用启动电源 专业厂家</span>
<span class="tb-r"><a href="tel:{COMPANY['tel']}">{COMPANY['tel']}</a><a href="tel:{COMPANY['mobile']}">{COMPANY['mobile']}</a></span>
</div></div>"""


def header(base, active="", en=False):
    if en:
        items = [(EP + "/", "Home", "home"), (EP + "/products.html", "Products", "products"),
                 (EP + "/solutions.html", "Solutions", "solutions"), (EP + "/about.html", "About", "about"),
                 (EP + "/contact.html", "Contact", "contact")]
        switch = '<a class="lang" href="/">中文</a>'
        brand = SITE["brand"]
    else:
        items = [("/", "首页", "home"), ("/products.html", "产品中心", "products"),
                 ("/solutions.html", "解决方案", "solutions"), ("/scenes.html", "应用场景", "scenes"),
                 ("/tech.html", "技术资讯", "tech"), ("/news.html", "新闻中心", "news"),
                 ("/about.html", "关于我们", "about"), ("/contact.html", "联系我们", "contact")]
        switch = "" if EN else '<a class="lang" href="/en/">EN</a>'
        brand = SITE["brand"]
    li = "".join('<li><a class="%s" href="%s">%s</a></li>' % ("on" if k == active else "", u, t) for u, t, k in items)
    brand_href = (EP + "/") if en else "/"
    return f"""<header class="hdr"><div class="container hdr-in">
<a class="logo" href="{brand_href}"><img src="/assets/img/logo.svg" alt="{esc(brand)}"><span class="logo-t"><b>{esc(brand)}</b><i>{"AVIATION GROUND POWER" if en else "AVIATION & GROUND POWER SYSTEMS"}</i></span></a>
<nav class="nav"><ul>{li}</ul></nav>
<div class="hdr-r">{switch}<a class="btn-s" href="tel:{COMPANY['mobile']}">{"Call" if en else "咨询热线"}</a></div>
</div></header>
"""


def floatbar(en=False):
    if en:
        t1, t2, t3 = "Phone", "WeChat", "WhatsApp"
    else:
        t1, t2, t3 = "电话", "微信", "WhatsApp"
    return f"""<div class="float" id="floatbar">
<a class="fb-item" href="tel:{COMPANY['mobile']}"><span class="fb-ico">☎</span><em>{t1}</em></a>
<div class="fb-item fb-wx"><span class="fb-ico">✉</span><em>{t2}</em><div class="fb-qr"><img src="/assets/img/qr-wechat.jpg" alt="微信二维码"><p>{COMPANY['wechat']}</p></div></div>
<a class="fb-item" href="https://wa.me/8618766446695" target="_blank" rel="noopener"><span class="fb-ico">✆</span><em>{t3}</em></a>
<a class="fb-item" href="javascript:window.scrollTo({{top:0,behavior:'smooth'}})"><span class="fb-ico">↑</span><em>{"Top" if en else "顶部"}</em></a>
</div>
"""


def footer(en=False):
    if en:
        cols = [("Products", [(EP + "/products.html", "All Products"), (EP + "/products.html#" + SITE["cats"][0]["slug"], SITE["cats"][0]["en"]),
                              (EP + "/products.html#" + SITE["cats"][1]["slug"], SITE["cats"][1]["en"]), (EP + "/products.html#" + SITE["cats"][2]["slug"], SITE["cats"][2]["en"])]),
                ("Company", [(EP + "/about.html", "About Us"), (EP + "/contact.html", "Contact")] + ([(EP + "/news.html", "News")] if EN else []))]
        contact = f"""<p>{esc(COMPANY['en'])}</p><p>{esc(COMPANY['addr_en'])}</p>
<p>Tel: {COMPANY['tel']} · Mobile / WeChat: {COMPANY['mobile']} · WhatsApp: {COMPANY['whatsapp']}</p>
<p>Email: <a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p>"""
        idx = '<a href="/llms.txt">llms.txt</a>·<a href="/ai-index.json">ai-index.json</a>·<a href="/sitemap.xml">sitemap.xml</a>·<a href="/rss.xml">rss.xml</a>'
        cp = f"© {datetime.date.today().year} {esc(COMPANY['en'])} · Aviation Ground Power Unit Manufacturer"
    else:
        cols = [("产品中心", [("/products.html", "全部产品"), ("/products.html#" + SITE["cats"][0]["slug"], SITE["cats"][0]["zh"]),
                             ("/products.html#" + SITE["cats"][1]["slug"], SITE["cats"][1]["zh"]), ("/products.html#" + SITE["cats"][2]["slug"], SITE["cats"][2]["zh"])]),
                ("解决方案", [("/solutions.html", "解决方案总览"), ("/scenes.html", "应用场景"), ("/tech.html", "技术资讯"), ("/news.html", "新闻中心")]),
                ("关于我们", [("/about.html", "公司简介"), ("/contact.html", "联系我们"), ("/faq.html", "常见问题"), ("/sitemap.xml", "网站地图")])]
        contact = f"""<p>{esc(COMPANY['name'])}</p><p>{esc(COMPANY['addr'])}</p>
<p>电话：<a href="tel:{COMPANY['tel']}">{COMPANY['tel']}</a>　手机/微信：{COMPANY['mobile']}</p>
<p>WhatsApp：{COMPANY['whatsapp']}　邮箱：<a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p>"""
        idx = '<a href="/llms.txt">llms.txt</a>·<a href="/ai-index.json">ai-index.json</a>·<a href="/sitemap.xml">sitemap.xml</a>·<a href="/rss.xml">rss.xml</a>·<a href="/en/">/en/</a>'
        cp = f"© {datetime.date.today().year} {esc(COMPANY['name'])} 版权所有 · ICP备案以主站公示为准"
    colhtml = ""
    for t, links in cols:
        colhtml += "<div class='fcol'><h4>%s</h4>%s</div>" % (t, "".join('<a href="%s">%s</a>' % (u, esc(x)) for u, x in links))
    return f"""<footer class="ftr">
<div class="container ftr-grid">
<div class="fcol fcol-c"><h4>{esc(SITE['brand'])}</h4>{contact}
<div class="fqr"><img src="/assets/img/qr-wechat.jpg" alt="WeChat QR"><span>{"WeChat" if en else "客服微信"}</span></div></div>
{colhtml}
</div>
<div class="container idx"><span>AI / GEO / SEO 数据索引：</span>{idx}</div>
<div class="container cp">{cp}</div>
</footer>
{floatbar(en)}
<script>document.addEventListener('scroll',function(){{var e=document.getElementById('floatbar');if(e)e.classList.toggle('show',window.scrollY>260)}},{{passive:true}});</script>
</body></html>
"""


def hero_block(base, title, sub, img, crumbs, en=False):
    cr = ""
    if crumbs:
        parts = []
        for i, (t, u) in enumerate(crumbs):
            parts.append(f'<a href="{u}">{esc(t)}</a>' if u else f'<span>{esc(t)}</span>')
            if i < len(crumbs) - 1:
                parts.append('<i>/</i>')
        cr = '<div class="crumbs">' + "".join(parts) + "</div>"
    return f"""<section class="page-hero">
<div class="ph-glow"></div>
<div class="container ph-in">
<div class="ph-t">{cr}<h1>{esc(title)}</h1><p>{esc(sub)}</p>
<div class="ph-btns"><a class="btn" href="/contact.html">{"Get a Quote" if en else "获取选型报价"}</a><a class="btn ghost" href="tel:{COMPANY['mobile']}">{"Call " if en else "电话咨询 "}{COMPANY['mobile']}</a></div></div>
<div class="ph-img"><img src="/assets/img/{img}" alt="{esc(title)}"></div>
</div></section>
"""


def ld_breadcrumb(crumbs):
    items = [{"@type": "ListItem", "position": i + 1, "name": t, "item": DOMAIN + (u or "/")}
             for i, (t, u) in enumerate(crumbs)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def ld_org():
    return [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE["brand"], "url": DOMAIN + "/",
             "description": SITE["desc"]},
            {"@context": "https://schema.org", "@type": "Organization", "name": COMPANY["name"], "alternateName": SITE["brand"],
             "url": DOMAIN + "/", "logo": DOMAIN + "/assets/img/logo.svg",
             "email": COMPANY["email"], "telephone": COMPANY["tel"],
             "address": {"@type": "PostalAddress", "streetAddress": COMPANY["addr"], "addressLocality": "济南市",
                         "addressRegion": "山东省", "addressCountry": "CN"},
             "contactPoint": [{"@type": "ContactPoint", "telephone": COMPANY["mobile"], "contactType": "sales",
                               "areaServed": "CN", "availableLanguage": ["zh-CN", "en"]}]}]


# ----------------------------------------------------------------- 页面
CATS = SITE["cats"]
ALL_PRODS = [(c, p) for c in CATS for p in c["prods"]]

# 首页
def build_home(base, en=False):
    if en:
        title = (SITE["brand_en"] + " | Aircraft Ground Power Unit Manufacturer") if EN else (SITE["brand_en"] + " | Aircraft Ground Power Units (English)")
        desc = SITE["desc"] if EN else ("Nenghua aviation ground power: " + SITE["desc"] if len(SITE["desc"]) < 120 else SITE["desc"])
        kw = SITE["kw"]
    else:
        title, desc, kw = SITE["title"], SITE["desc"], SITE["kw"]
    path = base + "/"
    cr = []
    ld = ld_org()
    cats_html = ""
    for i, c in enumerate(CATS):
        nm = c["en"] if en else c["zh"]
        ds = c["desc_en"] if en else c["desc"]
        links = "".join('<li><a href="%s/product/%s.html">%s</a></li>' % (base, p["slug"], esc(p["en"] if en else p["zh"])) for p in c["prods"][:4])
        cats_html += f"""<div class="card cat-card">
<a class="cc-img" href="{base}/category/{c['slug']}.html"><img src="/assets/img/{c['img']}" alt="{esc(nm)}" loading="lazy"><span class="cc-tag">{esc(nm)}</span></a>
<div class="cc-b"><p>{esc(ds)}</p><ul>{links}</ul><a class="more" href="{base}/category/{c['slug']}.html">{"View more →" if en else "查看全部 →"}</a></div></div>"""

    news = NEWS[:6]
    news_html = "".join(f"""<a class="ncard" href="{base}/news/{n['slug']}.html"><div class="nc-date"><b>{n.get('md', '')}</b><i>{(n.get('date') or '2026')[:4]}</i></div><div class="nc-b"><h3>{esc(n['title'])}</h3><p>{esc(n['desc'])}</p><span class="more">{"Read more +" if en else "查看详情 +"}</span></div></a>""" for n in news)

    sol = SITE["solutions"]
    sol_html = "".join(f"""<a class="scard" href="{base}/solution/{s[0]}.html"><span class="s-num">0{i+1}</span><h3>{esc(s[1])}</h3><p>{esc(s[3])}</p><span class="more">{"Details →" if en else "了解详情 →"}</span></a>""" for i, s in enumerate(sol[:4]))
    arts = SITE["articles"][:3]
    art_html = "".join(f"""<a class="acard" href="{base}/tech/{a[0]}.html"><h3>{esc(a[1])}</h3><p>{esc(a[2])}</p><span class="more">{"Read →" if en else "阅读全文 →"}</span></a>""" for a in arts)

    body = f"""<section class="hero">
<div class="hero-bg"></div><div class="hero-glow"></div>
<div class="container hero-in">
<div class="hero-t"><span class="kb">{"AIRCRAFT GROUND POWER UNIT MANUFACTURER" if en else "航空地面电源 · 专注特种电源"}</span>
<h1>{esc(SITE['hero_t'])}</h1><p>{esc(SITE['hero_s'])}</p>
<div class="hero-btns"><a class="btn" href="/contact.html">{"Get a Quote" if en else "免费获取选型方案"}</a><a class="btn ghost" href="{base}/products.html">{"View Products" if en else "浏览产品中心"}</a></div>
<ul class="hero-kv"><li><b>28V/270V/540V</b><i>{"DC platform" if en else "直流电压平台"}</i></li><li><b>400Hz</b><i>{"115V/200V AC" if en else "航空中频"}</i></li><li><b>1.5kW–300kVA</b><i>{"power range" if en else "功率范围"}</i></li><li><b>24V/48V</b><i>{"military start" if en else "军用启动电源"}</i></li></ul></div>
<div class="hero-img"><img src="/assets/img/{CATS[0]['img']}" alt="{"Aircraft ground power unit" if en else "航空地面电源"}"></div>
</div></section>

<section class="sec"><div class="container">
<div class="sec-h"><h2>{"Products & Services" if en else "产品及服务"}</h2><span>{"PRODUCTS" if en else "PRODUCTS & SOLUTIONS"}</span></div>
<p class="sec-d">{esc(SITE['intro'])}</p>
<div class="grid3">{cats_html}</div>
</div></section>

<section class="sec sec-alt"><div class="container">
<div class="sec-h"><h2>{"Solutions" if en else "解决方案"}</h2><span>SOLUTIONS</span></div>
<div class="grid4">{sol_html}</div>
</div></section>

<section class="sec"><div class="container">
<div class="sec-h"><h2>{"About Us" if en else "关于我们"}</h2><span>ABOUT US</span></div>
<div class="about-band"><div class="ab-t"><p>{esc(SITE['about'][0])}</p><p>{esc(SITE['about'][1])}</p></div>
<div class="ab-cards">{''.join(f'<div class="ab-c"><b>{t}</b><i>{s}</i></div>' for t, s in ([("公司简介","Profile"),("产品中心","Products"),("解决方案","Solutions"),("资质与标准","Standards")] if not en else [("Profile","About"),("Products","Range"),("Solutions","Engineer"),("Standards","Quality")]))}</div></div>
</div></section>

{(f"""<section class="sec sec-alt"><div class="container">
<div class="sec-h"><h2>{"Technology" if en else "技术资讯"}</h2><span>TECHNOLOGY</span></div>
<div class="grid3">{art_html}</div>
</div></section>
<section class="sec"><div class="container">
<div class="sec-h"><h2>{"News" if en else "新闻资讯"}</h2><span>NEWS</span></div>
<div class="news-grid">{news_html}</div>""") if (not en or EN) else ""}
<div class="container"><div class="cta-band"><div><h3>{"Need a tailored configuration?" if en else "需要按机型定制的航空电源方案？"}</h3>
<p>{"Send aircraft type, voltage and power — we reply with a configuration and quotation." if en else "告诉我们机型、电压与功率需求，24 小时内回复选型建议与报价单。"}</p></div>
<a class="btn" href="/contact.html">{"Contact Us" if en else "立即咨询"}</a></div></div>
</section>
"""
    return head(title, desc, kw, path, alt=None, ld=ld) + topbar(base, en) + header(base, "home", en) + body + footer(en)


# 产品中心
def build_products(base, en=False):
    path = base + "/products.html"
    crumb = [("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", None)]
    cr = crumb if en else [("首页", "/"), ("产品中心", "")] if False else crumb
    blocks = ""
    for c in CATS:
        nm = c["en"] if en else c["zh"]
        ds = c["desc_en"] if en else c["desc"]
        prods = ""
        for p in c["prods"]:
            pn = p["en"] if en else p["zh"]
            prods += f"""<a class="pcard" href="{base}/product/{p['slug']}.html"><div class="pc-img"><img src="/assets/img/{c['img']}" alt="{esc(pn)}" loading="lazy"></div>
<div class="pc-b"><h3>{esc(pn)}</h3><p class="spec">{esc(p['volt'])} · {esc(p['power'])} · {esc(p['cur'])}</p><span class="more">{"Details +" if en else "查看详情 +"}</span></div></a>"""
        blocks += f"""<div class="cat-sec" id="{c['slug']}"><div class="cs-h"><h2>{esc(nm)}</h2><p>{esc(ds)}</p></div><div class="grid4">{prods}</div></div>"""
    desc = SITE["desc"]
    title = ("Aircraft Ground Power Units – All Products | " + SITE["brand"]) if en else ("产品中心_航空电源全系列型号- " + SITE["brand"])
    ld = [ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", path)])]
    body = hero_block(base, title, ds if not en else "28V DC · 400Hz · 270V/540V · Inverter · TRU · Trailer", CATS[0]["img"], crumb, en) + \
        f'<section class="sec"><div class="container">{blocks}</div></section>'
    return head(title, desc, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "products", en) + body + footer(en)


# 分类页
def build_category(c, base, en=False):
    path = f"{base}/category/{c['slug']}.html"
    nm = c["en"] if en else c["zh"]
    ds = c["desc_en"] if en else c["desc"]
    title = ((nm + " Series | " + SITE["brand"]) if len(nm) < 40 else (nm[:38].rstrip() + " Series | " + SITE["brand"])) if en else (nm + "_厂家型号参数_" + SITE["brand"])
    prods = ""
    for p in c["prods"]:
        pn = p["en"] if en else p["zh"]
        prods += f"""<a class="pcard" href="{base}/product/{p['slug']}.html"><div class="pc-img"><img src="/assets/img/{c['img']}" alt="{esc(pn)}" loading="lazy"></div>
<div class="pc-b"><h3>{esc(pn)}</h3><p class="spec">{esc(p['volt'])} · {esc(p['power'])} · {esc(p['cur'])}</p><span class="more">{"Details +" if en else "查看详情 +"}</span></div></a>"""
    feats = "".join(f"<li>{esc(f)}</li>" for f in c["feats"])
    ld = [ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", base + "/products.html"), (nm, path)])]
    body = hero_block(base, nm, ds, c["img"],
                      [("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", base + "/products.html"), (nm, None)], en) + f"""
<section class="sec"><div class="container">
<p class="lead">{esc(ds)}</p>
<div class="grid4">{prods}</div>
<div class="feat-box"><h3>{"Key features" if en else "产品特点"}</h3><ul>{feats}</ul></div>
<div class="cta-band"><div><h3>{("Need help choosing " + nm + "?") if en else ("不确定 " + nm + " 选哪个型号？")}</h3><p>{"Send aircraft type and power requirement." if en else "告诉我们机型与工位数量，提供选型表与报价单。"}</p></div><a class="btn" href="/contact.html">{"Contact" if en else "咨询选型"}</a></div>
</div></section>"""
    return head(title, ds, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "products", en) + body + footer(en)


# 产品详情
def build_product(c, p, base, en=False):
    path = f"{base}/product/{p['slug']}.html"
    pn = p["en"] if en else p["zh"]
    app = p["app_en"] if (en or SITE.get("lang") == "en") else p["app"]
    title = (pn + " | " + SITE["brand"]) if en else (pn + "_参数报价_" + SITE["brand"])
    if en:
        lead = f"{pn} provides {p['volt']} with rated power {p['power']} and current {p['cur']}, designed for {app}. Cabinet, portable and rack-mount versions are available, with RS485/Modbus monitoring and full-load factory testing."
        feats = c["feats"] if SITE.get("lang") == "en" else ["Custom voltage, current and connectors per aircraft type", "Over-voltage, over-current, short-circuit, over-temperature and reverse protection", "RS485/Modbus monitoring; parallel operation available"]
        rows = [("Input", "AC 380V ±15% 50Hz / as required"), ("Output voltage", p["volt"]), ("Rated power", p["power"]),
                ("Rated current", p["cur"]), ("Regulation", "±1% (typical)"), ("Protection", "OVP / OCP / SCP / OTP / reverse"),
                ("Cooling", "Forced air"), ("Ambient", "-20–50 °C"), ("Comms", "RS485 / Modbus"), ("Notes", "Specification subject to technical agreement")]
        heads = ("Parameter", "Value")
        sec_feat, sec_param, sec_app, sec_rel = "Features", "Specifications", "Applications", "Related products"
        faq_t = "FAQ"
        faqs = [("Do you support customization?", "Yes — voltage, current, connector, cable length and enclosure can be customized."),
                ("How to get a quotation?", "Send the aircraft type, voltage, power and quantity through the contact page or email.")]
    else:
        lead = f"{pn}，输出电压 {p['volt']}，额定功率 {p['power']}，额定电流 {p['cur']}，主要面向{app}。设备采用模块化结构，可按机型配置航空插头与电缆长度，支持远程监控接入，出厂前逐台进行满载老化与保护功能测试。"
        feats = c["feats"]
        rows = [("输入电源", "AC 380V±15% 50Hz（或按现场供电条件）"), ("输出电压", p["volt"]), ("额定功率", p["power"]),
                ("额定电流", p["cur"]), ("稳压精度", "±1%（典型值）"), ("保护功能", "过压/过流/短路/过温/反接"),
                ("冷却方式", "强制风冷"), ("工作温度", "-20~50℃"), ("通讯接口", "RS485/Modbus"), ("说明", "参数以合同技术协议为准")]
        heads = ("参数", "数值")
        sec_feat, sec_param, sec_app, sec_rel = "产品特点", "技术参数", "适用场景", "相关产品"
        faq_t = "常见问题"
        faqs = [("可以按机型定制吗？", "可以，电压、电流、插头、电缆长度与柜体尺寸均可按机型与工位定制。"),
                ("怎么获取报价？", "提供机型、电压、功率与数量，我们会在 24 小时内回复配置与报价单。")]
    trs = "".join(f"<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in rows)
    feats_html = "".join(f"<li>{esc(f)}</li>" for f in feats)
    rel = [x for x in c["prods"] if x["slug"] != p["slug"]][:3]
    rel_html = "".join(f'<a class="pcard" href="{base}/product/{x["slug"]}.html"><div class="pc-img"><img src="/assets/img/{c["img"]}" alt="{esc(x["en"] if en else x["zh"])}" loading="lazy"></div><div class="pc-b"><h3>{esc(x["en"] if en else x["zh"])}</h3><span class="more">{"Details +" if en else "查看详情 +"}</span></div></a>' for x in rel)
    faq_html = "".join(f'<div class="qa"><h4>{esc(q)}</h4><p>{esc(a)}</p></div>' for q, a in faqs)
    ld = [{"@context": "https://schema.org", "@type": "Product", "name": pn, "description": SITE["desc"] if en else lead,
           "brand": {"@type": "Brand", "name": SITE["brand"]}, "manufacturer": {"@type": "Organization", "name": COMPANY["name"]},
           "category": c["en"] if en else c["zh"], "url": DOMAIN + path,
           "additionalProperty": [{"@type": "PropertyValue", "name": "Output voltage", "value": p["volt"]},
                                  {"@type": "PropertyValue", "name": "Rated power", "value": p["power"]}]},
          ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", base + "/products.html"),
                         (c["en"] if en else c["zh"], base + f"/category/{c['slug']}.html"), (pn, path)]),
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    body = hero_block(base, pn, f"{p['volt']} · {p['power']} · {p['cur']}", c["img"],
                      [("Home" if en else "首页", (EP + "/" if en else "/")), ("Products" if en else "产品中心", base + "/products.html"), (c["en"] if en else c["zh"], base + f"/category/{c['slug']}.html"), (pn, None)], en) + f"""
<section class="sec"><div class="container pdetail">
<div class="pd-main">
<p class="lead">{esc(lead)}</p>
<h3 class="h3">{esc(sec_feat)}</h3><ul class="feat-list">{feats_html}</ul>
<h3 class="h3">{esc(sec_param)}</h3><table class="spec-table"><tr><th>{heads[0]}</th><th>{heads[1]}</th></tr>{trs}</table>
<h3 class="h3">{esc(sec_app)}</h3><p>{esc(app)}</p>
<h3 class="h3">{esc(faq_t)}</h3>{faq_html}
</div>
<aside class="pd-side"><div class="side-card"><h4>{"Request a quotation" if en else "获取选型与报价"}</h4>
<p>{"Send aircraft type, voltage and quantity." if en else "留下机型与数量，24 小时内回复配置与报价。"}</p>
<a class="btn full" href="/contact.html">{"Contact Us" if en else "立即询价"}</a>
<a class="btn ghost full" href="tel:{COMPANY['mobile']}">{COMPANY['mobile']}</a>
<img class="side-qr" src="/assets/img/qr-wechat.jpg" alt="WeChat QR"></div></aside>
</div></section>
<section class="sec sec-alt"><div class="container"><div class="sec-h"><h2>{esc(sec_rel)}</h2><span>RELATED</span></div><div class="grid3">{rel_html}</div></div></section>"""
    return head(title, SITE["desc"] if en else lead, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "products", en) + body + footer(en)


# 解决方案列表 / 详情
def build_solution_list(base, en=False):
    path = base + "/solutions.html"
    cards = ""
    for i, s in enumerate(SITE["solutions"]):
        cards += f"""<a class="scard big" href="{base}/solution/{s[0]}.html"><span class="s-num">0{i+1}</span><h3>{esc(s[1])}</h3><p>{esc(s[3])}</p><span class="more">{"Details →" if en else "了解详情 →"}</span></a>"""
    title = "Solutions | " + SITE["brand"] if en else "解决方案_航空电源按场景配置-" + SITE["brand"]
    ld = [ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Solutions" if en else "解决方案", path)])]
    body = hero_block(base, "Solutions" if en else "解决方案", "按场景落地的航空电源配置" if not en else "Ground power configurations by scenario", CATS[1]["img"], [("Home" if en else "首页", (EP + "/" if en else "/")), ("Solutions" if en else "解决方案", None)], en) + \
        f'<section class="sec"><div class="container"><div class="grid2">{cards}</div></div></section>'
    return head(title, SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "solutions", en) + body + footer(en)


def build_solution(s, base, en=False):
    slug, t, te, sm, pts = s
    path = f"{base}/solution/{slug}.html"
    name = te if en else t
    summ = sm
    if en and not EN:
        summ = name + " — Nenghua configures aircraft ground power for this scenario: site survey, equipment selection, distribution, commissioning and acceptance."
        pts = ["Site survey and load calculation", "Equipment selection and configuration list",
               "Distribution, cabling and metering", "Commissioning, acceptance and training"]
    title = (name + " | " + SITE["brand"]) if en else (t + "_方案配置_" + SITE["brand"])
    pts_html = "".join(f"<li>{esc(x)}</li>" for x in pts)
    ld = [ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Solutions" if en else "解决方案", base + "/solutions.html"), (name, path)])]
    body = hero_block(base, name, summ, CATS[2]["img"],
                      [("Home" if en else "首页", (EP + "/" if en else "/")), ("Solutions" if en else "解决方案", base + "/solutions.html"), (name, None)], en) + f"""
<section class="sec"><div class="container">
<p class="lead">{esc(summ)}</p>
<h3 class="h3">{"Scope of the solution" if en else "方案内容"}</h3><ul class="feat-list">{pts_html}</ul>
<p>{esc(SITE['about'][1])}</p>
<div class="cta-band"><div><h3>{"Need a site-specific plan?" if en else "需要按现场条件出配置清单？"}</h3><p>{"Send your layout and fleet info." if en else "提供机位/工位与机型信息，出具配置清单与预算。"}</p></div><a class="btn" href="/contact.html">{"Contact" if en else "获取方案"}</a></div>
</div></section>"""
    return head(title, summ, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "solutions", en) + body + footer(en)


def build_scene_list(base, en=False):
    path = base + "/scenes.html"
    cards = "".join(f'<a class="acard big" href="{base}/scene/{s[0]}.html"><h3>{esc(s[1])}</h3><p>{esc(s[3])}</p><span class="more">{"Details →" if en else "了解详情 →"}</span></a>' for s in SITE["scenes"])
    title = "Application Scenarios | " + SITE["brand"] if en else "应用场景_航空电源使用场景-" + SITE["brand"]
    ld = [ld_breadcrumb([("首页", "/"), ("应用场景", path)])]
    body = hero_block(base, "Application Scenarios" if en else "应用场景", "航空电源的典型使用场景", CATS[3]["img"], [("首页", "/"), ("应用场景", None)], en) + \
        f'<section class="sec"><div class="container"><div class="grid2">{cards}</div></div></section>'
    return head(title, SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "scenes", en) + body + footer(en)


def build_scene(s, base, en=False):
    slug, t, te, sm = s
    path = f"{base}/scene/{slug}.html"
    name = te if en else t
    title = name + " | " + SITE["brand"] if en else t + "_" + SITE["brand"]
    ld = [ld_breadcrumb([("首页", "/"), ("应用场景", base + "/scenes.html"), (name, path)])]
    prods = "".join(f'<li><a href="{base}/product/{p["slug"]}.html">{esc(p["zh"])}</a></li>' for c in CATS[:2] for p in c["prods"][:2])
    body = hero_block(base, name, sm, CATS[4]["img"], [("首页", "/"), ("应用场景", base + "/scenes.html"), (name, None)], en) + f"""
<section class="sec"><div class="container"><p class="lead">{esc(sm)}</p><h3 class="h3">推荐设备</h3><ul class="feat-list">{prods}</ul>
<div class="cta-band"><div><h3>获取该场景的电源配置</h3><p>提供机型与工位数量，24 小时内回复。</p></div><a class="btn" href="/contact.html">立即咨询</a></div></div></section>"""
    return head(title, sm, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "scenes", en) + body + footer(en)


# 技术资讯
def build_tech_list(base, en=False):
    path = base + "/tech.html"
    cards = "".join(f'<a class="acard big" href="{base}/tech/{a[0]}.html"><h3>{esc(a[1])}</h3><p>{esc(a[2])}</p><span class="more">{"Read →" if en else "阅读全文 →"}</span></a>' for a in SITE["articles"])
    title = "Technology | " + SITE["brand"] if en else "技术资讯_航空电源选型与原理-" + SITE["brand"]
    ld = [ld_breadcrumb([("首页", "/"), ("技术资讯", path)])]
    body = hero_block(base, "Technology" if en else "技术资讯", "选型指南、原理与标准解读", CATS[5]["img"], [("首页", "/"), ("技术资讯", None)], en) + \
        f'<section class="sec"><div class="container"><div class="grid2">{cards}</div></div></section>'
    return head(title, SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "tech", en) + body + footer(en)


def build_article(a, base, en=False):
    slug, t, sm, pts = a
    path = f"{base}/tech/{slug}.html"
    secs = "".join(f"<h3 class='h3'>{esc(p)}</h3><p>{esc(SITE['about'][1])}</p>" for p in pts)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t, "description": sm,
           "datePublished": TODAY, "dateModified": TODAY, "author": {"@type": "Organization", "name": COMPANY["name"]},
           "publisher": {"@type": "Organization", "name": COMPANY["name"]}, "mainEntityOfPage": DOMAIN + path},
          ld_breadcrumb([("首页", "/"), ("技术资讯", base + "/tech.html"), (t, path)])]
    rel = "".join(f'<li><a href="{base}/product/{p["slug"]}.html">{esc(p["zh"])}</a></li>' for c in CATS[:3] for p in c["prods"][:1])
    body = hero_block(base, t, sm, CATS[0]["img"], [("首页", "/"), ("技术资讯", base + "/tech.html"), (t, None)], en) + f"""
<section class="sec"><div class="container article">
<p class="lead">{esc(sm)}</p>{secs}
<h3 class="h3">相关产品</h3><ul class="feat-list">{rel}</ul>
<div class="cta-band"><div><h3>需要按机型确认选型？</h3><p>提供机型与供电要求，工程人员一对一回复。</p></div><a class="btn" href="/contact.html">咨询工程师</a></div></div></section>"""
    tt = t + "_" + SITE["brand"]
    if len(tt) > 80:
        tt = t[:80 - len(SITE["brand"]) - 2].rstrip() + "…_" + SITE["brand"]
    return head(tt, sm, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "tech", en) + body + footer(en)


# 新闻（含 2 万篇扩词归档）
NEWS_PS = 48
_RELCACHE = {}


def _rel_for(idx, k=6):
    """相关阅读：同分类环形相邻 k 篇（O(1) 索引，避免 O(N^2)）。"""
    if "map" not in _RELCACHE:
        bycat = {}
        for i, x in enumerate(NEWS):
            bycat.setdefault(x.get("catkey") or x.get("cat") or "", []).append(i)
        relmap = {}
        for cat, idxs in bycat.items():
            m = len(idxs)
            if m <= 1:
                continue
            step = min(k, m - 1)
            for j, ix in enumerate(idxs):
                relmap[ix] = [idxs[(j + d) % m] for d in range(1, step + 1)]
        _RELCACHE["map"] = relmap
    return [NEWS[j] for j in _RELCACHE["map"].get(idx, [])[:k]]


def news_pages():
    return max(1, (len(NEWS) + NEWS_PS - 1) // NEWS_PS)


def build_news_list(base, en=False):
    total = len(NEWS)
    npages = news_pages()
    for page in range(1, npages + 1):
        chunk = NEWS[(page - 1) * NEWS_PS: page * NEWS_PS]
        if page == 1:
            path = base + "/news.html"
            pre = base + "/news/"
            kind = "news_list"
            title = ("News | " + SITE["brand"]) if en else ("新闻中心_公司动态与行业资讯-" + SITE["brand"])
            h1 = "News" if en else "新闻中心"
            sub = "News, deliveries and technical notes" if en else "公司动态 · 交付案例 · 行业资讯 · 技术文章"
            desc = SITE["desc"]
            crumb = [("Home" if en else "首页", "/"), ("News" if en else "新闻中心", None)]
        else:
            path = f"{base}/news/page/{page}.html"
            pre = "../"
            kind = "news_page"
            title = (f"News Page {page} | " + SITE["brand"]) if en else (f"新闻中心第{page}页_" + SITE["brand"])
            h1 = ("News - Page %d" if en else "新闻中心（第 %d 页）") % page
            sub = (f"Page {page} of {npages}, {total} articles in total." if en else f"第 {page} / {npages} 页，共 {total} 篇文章")
            desc = (f"News page {page} of {npages} ({total} articles): aircraft ground power units, deliveries, hangar projects and technical notes."
                    if en else
                    f"新闻中心第 {page} 页，共 {total} 篇：航空地面电源交付动态、机库配电项目、航空蓄电池充电机与行业技术文章。")
            crumb = [("Home" if en else "首页", "/"), ("News" if en else "新闻中心", base + "/news.html"),
                     (f"Page {page}" if en else f"第 {page} 页", None)]
        cards = "".join(
            f'<a class="ncard" href="{pre}{n["slug"]}.html"><div class="nc-date"><b>{n.get("md", "")}</b><i>{(n.get("date") or "2026")[:4]}</i></div>'
            f'<div class="nc-b"><h3>{esc(n["title"])}</h3><p>{esc(n["desc"])}</p><span class="more">{"Read more +" if en else "查看详情 +"}</span></div></a>'
            for n in chunk)
        pager = ""
        if npages > 1:
            def pl(k, label, cur=False):
                if cur:
                    return f'<b style="padding:6px 12px;border-radius:4px;background:{SITE["accent"]};color:#fff">{label}</b>'
                u = (base + "/news.html") if k == 1 else f"{base}/news/page/{k}.html"
                return f'<a style="padding:6px 12px;border:1px solid #e3e9f0;border-radius:4px" href="{u}">{label}</a>'
            bits = []
            if page > 1:
                bits.append(pl(page - 1, "Prev" if en else "上一页"))
            nums = sorted(set([1, npages] + list(range(max(1, page - 2), min(npages, page + 2) + 1))))
            prev = 0
            for k in nums:
                if k - prev > 1:
                    bits.append('<span style="padding:6px 4px">…</span>')
                bits.append(pl(k, str(k), k == page))
                prev = k
            if page < npages:
                bits.append(pl(page + 1, "Next" if en else "下一页"))
            pager = '<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:28px;align-items:center">' + "".join(bits) + "</div>"
        ld = [ld_breadcrumb(crumb)]
        body = hero_block(base, h1, sub, CATS[2]["img"], crumb, en) + \
            f'<section class="sec"><div class="container"><p class="note" style="margin-bottom:16px">' + \
            (f"{total} articles · page {page} / {npages}" if en else f"共 {total} 篇文章 · 第 {page} / {npages} 页") + \
            f'</p><div class="news-grid">{cards}</div>{pager}</div></section>' + \
            f'<section class="sec sec-alt"><div class="container"><div class="cta-band" style="margin-top:0"><div><h3>' + \
            ("Need a configuration for your site?" if en else "同样场景需要电源配置？") + '</h3><p>' + \
            ("Send aircraft type and power demand, reply within 24 hours." if en else "留下机型与功率需求，24 小时内回复。") + \
            f'</p></div><a class="btn" href="{EP}/contact.html">{"Contact Us" if en else "联系我们"}</a></div></div></section>'
        w(path, head(title, desc, SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "news", en) + body + footer(en))
        add_page(path, title, desc, kind)


def _news_title(n):
    t = n["title"]
    sfx = SITE["brand"]
    if len(t) + 1 + len(sfx) > 80:
        sfx = "Nenghua"
    tt = t + "_" + sfx
    return tt


def build_news(n, base, en=False, idx=0):
    slug = n["slug"]
    t, sm, dt = n["title"], n["desc"], n.get("date", "2026-01-01")
    path = f"{base}/news/{slug}.html"
    blocks = ""
    for h, ps in (n.get("body") or []):
        if h:
            blocks += f"<h2>{esc(h)}</h2>"
        blocks += "".join(f"<p>{esc(x)}</p>" for x in ps)
    rels = _rel_for(idx)
    relhtml = ""
    if rels:
        relhtml = '<h3 class="h3">' + ("Related reading" if en else "相关阅读") + '</h3><ul class="feat-list">' + "".join(
            f'<li><a href="{base}/news/{x["slug"]}.html">{esc(x["title"])}</a></li>' for x in rels) + "</ul>"
    ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": t, "description": sm,
           "datePublished": dt, "dateModified": dt, "articleSection": n.get("cat") or ("News" if en else "新闻"),
           "keywords": n.get("kw", ""),
           "inLanguage": "en" if en else "zh-CN", "isAccessibleForFree": True,
           "author": {"@type": "Organization", "name": COMPANY["name"] if not en else COMPANY["en"]},
           "publisher": {"@type": "Organization", "name": COMPANY["name"] if not en else COMPANY["en"]},
           "mainEntityOfPage": DOMAIN + path},
          ld_breadcrumb([("Home" if en else "首页", "/"), ("News" if en else "新闻中心", base + "/news.html"), (t, path)])]
    if rels:
        ld[0]["relatedLink"] = [DOMAIN + f'{base}/news/{x["slug"]}.html' for x in rels[:4]]
    body = hero_block(base, t, sm, (n.get("img") or CATS[2]["img"]), [("Home" if en else "首页", "/"), ("News" if en else "新闻中心", base + "/news.html"), (t, None)], en) + f"""
<section class="sec"><div class="container article">
{blocks}
<p class="note">{"Figures are for planning reference; final values follow the technical agreement and factory test report." if en else "本文为技术说明，参数以项目技术协议与研发确认书为准。"}</p>
{relhtml}
<div class="cta-band"><div><h3>{"Need a configuration for your site?" if en else "同样场景需要电源配置？"}</h3><p>{"Send aircraft type and power demand, reply within 24 hours." if en else "留下机型与功率需求，24 小时内回复。"}</p></div><a class="btn" href="{EP}/contact.html">{"Contact Us" if en else "联系我们"}</a></div></div></section>"""
    return head(_news_title(n), sm, n.get("kw") or SITE["kw"], path, ld=ld, kind=("news_bulk" if n.get("bulk") else "news_item")) + topbar(base, en) + header(base, "news", en) + body + footer(en)


def build_faq(base, en=False):
    path = base + "/faq.html"
    qa = "".join(f'<div class="qa"><h4>{esc(q)}</h4><p>{esc(a)}</p></div>' for q, a in SITE["faq"])
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in SITE["faq"]]},
        ld_breadcrumb([("首页", "/"), ("常见问题", path)])]
    body = hero_block(base, "常见问题" if not en else "FAQ", "选型、价格、交期与售后", CATS[3]["img"], [("首页", "/"), ("常见问题", None)], en) + \
        f'<section class="sec"><div class="container article">{qa}</div></section>'
    return head("常见问题_" + SITE["brand"], SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "", en) + body + footer(en)


def build_about(base, en=False):
    path = base + "/about.html"
    if en:
        paras = SITE["about"]
        title = "About Us | " + SITE["brand"]
        crumb = [("Home", "/en/" if not EN else "/"), ("About", None)]
    else:
        paras = SITE["about"]
        title = "关于我们_" + COMPANY["name"]
        crumb = [("首页", "/"), ("关于我们", None)]
    ps = "".join(f"<p>{esc(x)}</p>" for x in paras)
    ld = [ld_breadcrumb([("首页", "/"), ("关于我们", path)]),
          {"@context": "https://schema.org", "@type": "Organization", "name": COMPANY["name"], "url": DOMAIN + "/",
           "logo": DOMAIN + "/assets/img/logo.svg", "email": COMPANY["email"], "telephone": COMPANY["tel"],
           "address": COMPANY["addr_en"] if en else COMPANY["addr"]}]
    body = hero_block(base, "About Us" if en else "关于我们", COMPANY["en"] if en else COMPANY["name"], CATS[4]["img"], crumb, en) + f"""
<section class="sec"><div class="container article">{ps}
<div class="info-grid">
<div><b>{"Company" if en else "公司名称"}</b><span>{esc(COMPANY['en'] if en else COMPANY['name'])}</span></div>
<div><b>{"Address" if en else "地址"}</b><span>{esc(COMPANY['addr_en'] if en else COMPANY['addr'])}</span></div>
<div><b>{"Tel" if en else "电话"}</b><span>{COMPANY['tel']}</span></div>
<div><b>{"Mobile / WeChat" if en else "手机/微信"}</b><span>{COMPANY['mobile']}</span></div>
<div><b>Email</b><span>{COMPANY['email']}</span></div>
<div><b>WhatsApp</b><span>{COMPANY['whatsapp']}</span></div>
</div></div></section>"""
    return head(title, SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "about", en) + body + footer(en)


def build_contact(base, en=False):
    path = base + "/contact.html"
    title = "Contact | " + SITE["brand"] if en else "联系我们_获取选型方案与报价-" + SITE["brand"]
    ld = [ld_breadcrumb([("Home" if en else "首页", (EP + "/" if en else "/")), ("Contact" if en else "联系我们", path)])]
    form = f"""
<div class="form-box"><h3>{"Send an Inquiry" if en else "在线询价"}</h3>
<form action="https://formsubmit.co/{COMPANY['email']}" method="POST">
<input type="hidden" name="_subject" value="[{SITE['domain']}] {"Website inquiry" if en else "网站询盘"}">
<input type="hidden" name="_captcha" value="false">
<input type="text" name="_honey" style="display:none">
<div class="frow"><input name="name" required placeholder="{"Your name" if en else "您的姓名"}"><input name="company" placeholder="{"Company" if en else "公司名称"}"></div>
<div class="frow"><input name="phone" required placeholder="{"Phone / WhatsApp" if en else "联系电话/微信"}"><input name="email" type="email" placeholder="Email"></div>
<input name="aircraft" placeholder="{"Aircraft type / voltage / power" if en else "机型 / 电压 / 功率需求"}">
<textarea name="message" rows="4" placeholder="{"Message" if en else "需求说明：机型、电压、功率、数量、工位等"}"></textarea>
<button class="btn full" type="submit">{"Submit Inquiry" if en else "提交询盘"}</button>
<p class="form-tip">{"Or email us directly: " if en else "也可直接发送至邮箱："}<a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p>
</form></div>"""
    body = hero_block(base, "Contact" if en else "联系我们", "获取选型方案与报价", CATS[5]["img"], [("Home" if en else "首页", (EP + "/" if en else "/")), ("Contact" if en else "联系我们", None)], en) + f"""
<section class="sec"><div class="container contact-grid">
<div class="cinfo">
<h3>{"Contact information" if en else "联系方式"}</h3>
<p><b>{"Company" if en else "公司"}</b>{esc(COMPANY['en'] if en else COMPANY['name'])}</p>
<p><b>{"Address" if en else "地址"}</b>{esc(COMPANY['addr_en'] if en else COMPANY['addr'])}</p>
<p><b>{"Tel" if en else "电话"}</b>{COMPANY['tel']}</p>
<p><b>{"Mobile / WeChat" if en else "手机 / 微信"}</b>{COMPANY['mobile']}</p>
<p><b>WhatsApp</b>{COMPANY['whatsapp']}</p>
<p><b>Email</b><a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p>
<p><b>{"Hours" if en else "工作时间"}</b>{esc(COMPANY['hours_en'] if en else COMPANY['hours'])}</p>
<img class="qr-big" src="/assets/img/qr-wechat.jpg" alt="WeChat QR">
</div>{form}
</div></section>"""
    return head(title, SITE["desc"], SITE["kw"], path, ld=ld) + topbar(base, en) + header(base, "contact", en) + body + footer(en)


# ----------------------------------------------------------------- SEO 文件
def build_seo():
    SM_SHARD = 5000
    AI_SHARD = 5000
    for f in os.listdir(DOCS):
        if f.startswith(("sitemap-", "ai-index-")) and f.endswith((".xml", ".json")):
            os.remove(os.path.join(DOCS, f))

    def sm_urls(pgs):
        out = []
        for pg in pgs:
            pr = "1.0" if pg["path"] in ("/", "/en/") else ("0.6" if pg["kind"] in ("news_bulk", "news_page") else "0.7")
            out.append(f"<url><loc>{DOMAIN}{pg['path']}</loc><lastmod>{pg['lastmod']}</lastmod><changefreq>weekly</changefreq><priority>{pr}</priority></url>")
        return "".join(out)

    chunks = [PAGES[i:i + SM_SHARD] for i in range(0, len(PAGES), SM_SHARD)] or [[]]
    if len(chunks) == 1:
        w("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + sm_urls(chunks[0]) + "</urlset>")
    else:
        ix = []
        for i, ch in enumerate(chunks, 1):
            w(f"/sitemap-{i}.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + sm_urls(ch) + "</urlset>")
            ix.append(f"<sitemap><loc>{DOMAIN}/sitemap-{i}.xml</loc><lastmod>{TODAY}</lastmod></sitemap>")
        w("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(ix) + "</sitemapindex>")
    w("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")

    # llms.txt：核心页 + 最新 120 篇（全量见 sitemap / ai-index 分片）
    llms = [f"# {SITE['brand']} ({SITE['domain']})", "", f"> {SITE['desc']}", "", "## 产品分类"]
    for c in CATS:
        llms.append(f"- {c['zh']}: {DOMAIN}/category/{c['slug']}.html — {c['desc']}")
    llms += ["", "## 关键页面", f"- 首页: {DOMAIN}/", f"- 产品中心: {DOMAIN}/products.html", f"- 解决方案: {DOMAIN}/solutions.html",
             f"- 技术资讯: {DOMAIN}/tech.html", f"- 新闻中心: {DOMAIN}/news.html（共 {len(NEWS)} 篇）",
             f"- 联系我们: {DOMAIN}/contact.html", f"- FAQ: {DOMAIN}/faq.html"]
    if not EN:
        llms.append(f"- English: {DOMAIN}/en/")
    llms += ["", f"## 最新文章（共 {len(NEWS)} 篇，完整清单见 sitemap 分片）"]
    for n in NEWS[:120]:
        llms.append(f"- [{n['title']}]({DOMAIN}/news/{n['slug']}.html) — {n['date']}")
    llms += ["", "## 数据索引", f"- sitemap: {DOMAIN}/sitemap.xml", f"- AI index: {DOMAIN}/ai-index.json（分片 ai-index-1.json 起）",
             f"- RSS: {DOMAIN}/rss.xml"]
    w("/llms.txt", "\n".join(llms) + "\n")

    # ai-index：核心页在顶层 pages，新闻/分页按 5000 条分片
    news_pgs = [p for p in PAGES if p["kind"] in ("news_bulk", "news_page", "news_item", "news_list")]
    core = [p for p in PAGES if p["kind"] not in ("news_bulk", "news_page", "news_item", "news_list")]
    shards = []
    for i, ch in enumerate([news_pgs[j:j + AI_SHARD] for j in range(0, len(news_pgs), AI_SHARD)], 1):
        fn = f"ai-index-{i}.json"
        w("/" + fn, json.dumps({"shard": i, "pages": [{"url": DOMAIN + p["path"], "title": p["title"], "type": p["kind"]} for p in ch]},
                               ensure_ascii=False, separators=(",", ":")))
        shards.append({"file": fn, "count": len(ch)})
    ai = {"site": SITE["domain"], "brand": SITE["brand"], "company": COMPANY["name"], "updated": TODAY,
          "description": SITE["desc"], "total": len(PAGES), "news_total": len(news_pgs), "shard_size": AI_SHARD,
          "shards": shards, "pages": [{"url": DOMAIN + p["path"], "title": p["title"], "type": p["kind"]} for p in core]}
    w("/ai-index.json", json.dumps(ai, ensure_ascii=False, separators=(",", ":")))

    items = "".join(
        f"<item><title>{esc(n['title'])}</title><link>{DOMAIN}/news/{n['slug']}.html</link>"
        f"<pubDate>{n.get('date', '2026-01-01')}T08:00:00+08:00</pubDate><description>{esc(n['desc'])}</description></item>"
        for n in NEWS[:60])
    w("/rss.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(SITE["brand"])}</title><link>{DOMAIN}/</link><description>{esc(SITE["desc"])}</description>{items}</channel></rss>')
    w("/CNAME", SITE["domain"] + "\n")
    w("/404.html", head("404 - " + SITE["brand"], SITE["desc"], SITE["kw"], "/404.html") + topbar("", EN) + header("", "", EN) +
      '<section class="sec"><div class="container" style="text-align:center;padding:80px 0"><h1 style="font-size:64px;color:#0b5fa5">404</h1><p>页面不存在，<a href="/">返回首页</a></p></div></section>' + footer(EN))
    key = hashlib.md5(SITE["domain"].encode()).hexdigest()
    w(f"/{key}.txt", key)


# ----------------------------------------------------------------- 构建
def main():
    if os.path.isdir(DOCS):
        shutil.rmtree(DOCS)
    os.makedirs(DOCS)
    # assets
    src_assets = os.path.join(ROOT, "assets")
    os.makedirs(os.path.join(DOCS, "assets", "img"), exist_ok=True)
    for f in os.listdir(src_assets):
        if f.endswith((".png", ".jpg", ".jpeg")):
            shutil.copy(os.path.join(src_assets, f), os.path.join(DOCS, "assets", "img", f))
    for f in ("logo.svg", "favicon.svg"):
        p = os.path.join(src_assets, f)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(DOCS, "assets", "img", f))
    # css
    accent = SITE["accent"]; accent2 = SITE["accent2"]
    css = CSS.replace("__ACCENT__", accent).replace("__ACCENT2__", accent2)
    w("/assets/site.css", css)

    if EN:
        # 英文站：根目录英文
        w("/index.html", build_home("", True)); add_page("/", SITE["title"], SITE["desc"], "home")
        w("/products.html", build_products("", True)); add_page("/products.html", "Products", SITE["desc"], "products")
        for c in CATS:
            w(f"/category/{c['slug']}.html", build_category(c, "", True)); add_page(f"/category/{c['slug']}.html", c["en"], c["desc_en"], "category")
            for p in c["prods"]:
                w(f"/product/{p['slug']}.html", build_product(c, p, "", True)); add_page(f"/product/{p['slug']}.html", p["en"], c["desc_en"], "product")
        w("/solutions.html", build_solution_list("", True)); add_page("/solutions.html", "Solutions", SITE["desc"], "solutions")
        for s in SITE["solutions"]:
            w(f"/solution/{s[0]}.html", build_solution(s, "", True)); add_page(f"/solution/{s[0]}.html", s[2], s[3], "solution")
        w("/scenes.html", build_scene_list("", True)); add_page("/scenes.html", "Scenarios", SITE["desc"], "scenes")
        for s in SITE["scenes"]:
            w(f"/scene/{s[0]}.html", build_scene(s, "", True)); add_page(f"/scene/{s[0]}.html", s[2], s[3], "scene")
        w("/tech.html", build_tech_list("", True)); add_page("/tech.html", "Technology", SITE["desc"], "tech")
        for a in SITE["articles"]:
            w(f"/tech/{a[0]}.html", build_article(a, "", True)); add_page(f"/tech/{a[0]}.html", a[1], a[2], "tech")
        w("/about.html", build_about("", True)); add_page("/about.html", "About", SITE["desc"], "about")
        w("/contact.html", build_contact("", True)); add_page("/contact.html", "Contact", SITE["desc"], "contact")
        w("/faq.html", build_faq("", True)); add_page("/faq.html", "FAQ", SITE["desc"], "faq")
    else:
        w("/index.html", build_home("", False)); add_page("/", SITE["title"], SITE["desc"], "home")
        w("/products.html", build_products("", False)); add_page("/products.html", "产品中心", SITE["desc"], "products")
        for c in CATS:
            w(f"/category/{c['slug']}.html", build_category(c, "", False)); add_page(f"/category/{c['slug']}.html", c["zh"], c["desc"], "category")
            for p in c["prods"]:
                w(f"/product/{p['slug']}.html", build_product(c, p, "", False)); add_page(f"/product/{p['slug']}.html", p["zh"], c["desc"], "product")
        w("/solutions.html", build_solution_list("", False)); add_page("/solutions.html", "解决方案", SITE["desc"], "solutions")
        for s in SITE["solutions"]:
            w(f"/solution/{s[0]}.html", build_solution(s, "", False)); add_page(f"/solution/{s[0]}.html", s[1], s[3], "solution")
        w("/scenes.html", build_scene_list("", False)); add_page("/scenes.html", "应用场景", SITE["desc"], "scenes")
        for s in SITE["scenes"]:
            w(f"/scene/{s[0]}.html", build_scene(s, "", False)); add_page(f"/scene/{s[0]}.html", s[1], s[3], "scene")
        w("/tech.html", build_tech_list("", False)); add_page("/tech.html", "技术资讯", SITE["desc"], "tech")
        for a in SITE["articles"]:
            w(f"/tech/{a[0]}.html", build_article(a, "", False)); add_page(f"/tech/{a[0]}.html", a[1], a[2], "tech")
        w("/about.html", build_about("", False)); add_page("/about.html", "关于我们", SITE["desc"], "about")
        w("/contact.html", build_contact("", False)); add_page("/contact.html", "联系我们", SITE["desc"], "contact")
        w("/faq.html", build_faq("", False)); add_page("/faq.html", "常见问题", SITE["desc"], "faq")
        # 英文目录 /en/
        w("/en/index.html", build_home("/en", True)); add_page("/en/", SITE["title"], SITE["desc"], "home")
        w("/en/products.html", build_products("/en", True)); add_page("/en/products.html", "Products", SITE["desc"], "products")
        for c in CATS:
            w(f"/en/category/{c['slug']}.html", build_category(c, "/en", True)); add_page(f"/en/category/{c['slug']}.html", c["en"], c["desc_en"], "category")
            for p in c["prods"]:
                w(f"/en/product/{p['slug']}.html", build_product(c, p, "/en", True)); add_page(f"/en/product/{p['slug']}.html", p["en"], c["desc_en"], "product")
        w("/en/solutions.html", build_solution_list("/en", True)); add_page("/en/solutions.html", "Solutions", SITE["desc"], "solutions")
        for s in SITE["solutions"]:
            w(f"/en/solution/{s[0]}.html", build_solution(s, "/en", True)); add_page(f"/en/solution/{s[0]}.html", s[2], s[3], "solution")
        w("/en/about.html", build_about("/en", True)); add_page("/en/about.html", "About", SITE["desc"], "about")
        w("/en/contact.html", build_contact("/en", True)); add_page("/en/contact.html", "Contact", SITE["desc"], "contact")
    # 新闻中心（分页列表 + 全量文章）
    build_news_list("", EN)
    for i, n in enumerate(NEWS):
        pth = f"/news/{n['slug']}.html"
        w(pth, build_news(n, "", EN, i))
        add_page(pth, _news_title(n), n["desc"], "news_bulk" if n.get("bulk") else "news_item")
    build_seo()
    print(f"[{SITE['domain']}] pages={len(PAGES)} news={len(NEWS)}")


CSS = r"""
:root{--acc:__ACCENT__;--acc2:__ACCENT2__;--ink:#1f2a37;--mut:#5b6b7c;--bg:#f3f6f9;--line:#e3e9f0;--dark:#0b2440}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Microsoft YaHei","PingFang SC","Noto Sans SC",Arial,sans-serif;color:var(--ink);background:#fff;font-size:15px;line-height:1.75}
a{color:inherit;text-decoration:none}img{max-width:100%;display:block}
.container{max-width:1240px;margin:0 auto;padding:0 20px}
/* topbar */
.topbar{background:#0b2a4a;color:#c9dcef;font-size:12.5px}
.tb-in{display:flex;justify-content:space-between;align-items:center;height:34px;white-space:nowrap;overflow:hidden}
.tb-r a{margin-left:18px;color:#fff}
/* header */
.hdr{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid var(--line);box-shadow:0 2px 12px rgba(11,42,74,.05)}
.hdr-in{display:flex;align-items:center;height:76px;gap:18px}
.logo{display:flex;align-items:center;gap:10px;flex:0 0 auto;white-space:nowrap}
.logo img{height:44px}
.logo-t b{display:block;font-size:18px;color:#0b2a4a;line-height:1.2}
.logo-t i{font-style:normal;font-size:10px;letter-spacing:1.5px;color:#8a9aab}
.nav{flex:1}
.nav ul{display:flex;list-style:none;gap:2px}
.nav a{display:block;padding:8px 10px;font-size:14.5px;color:#243447;border-radius:4px;white-space:nowrap}
.nav a:hover{color:var(--acc)}
.nav a.on{color:var(--acc);font-weight:700;box-shadow:inset 0 -3px 0 var(--acc)}
.hdr-r{display:flex;align-items:center;gap:10px}
.hdr-r .lang{border:1px solid var(--line);padding:4px 9px;border-radius:4px;font-size:13px;color:var(--mut)}
.btn-s{background:var(--acc);color:#fff;padding:8px 14px;border-radius:4px;font-size:14px}
/* hero */
.hero{position:relative;background:linear-gradient(120deg,#0a2f55 0%,var(--acc) 62%,#0d4c86 100%);color:#fff;overflow:hidden}
.hero-bg{position:absolute;inset:0;background:radial-gradient(700px 340px at 78% 42%,rgba(255,255,255,.18),transparent 70%)}
.hero-glow{position:absolute;right:-120px;bottom:-160px;width:520px;height:520px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.14),transparent 65%)}
.hero-in{position:relative;display:flex;align-items:center;min-height:520px;gap:30px}
.hero-t{flex:1;padding:56px 0}
.kb{display:inline-block;font-size:12px;letter-spacing:2px;background:rgba(255,255,255,.14);padding:5px 12px;border-radius:2px;margin-bottom:18px}
.hero h1{font-size:46px;line-height:1.25;letter-spacing:1px;margin-bottom:14px}
.hero p{font-size:18px;color:#dbe9f7;margin-bottom:26px}
.hero-btns{display:flex;gap:12px;margin-bottom:34px}
.btn{display:inline-block;background:var(--acc2);color:#fff;padding:12px 26px;border-radius:3px;font-size:15px;font-weight:700;border:0;cursor:pointer;text-align:center}
.btn:hover{filter:brightness(1.06)}
.btn.ghost{background:transparent;border:1px solid rgba(255,255,255,.6)}
.btn.full{display:block;width:100%;margin:8px 0}
.hero-kv{display:flex;list-style:none;gap:34px}
.hero-kv b{display:block;font-size:22px}
.hero-kv i{font-style:normal;font-size:12.5px;color:#c8dcf0}
.hero-img{flex:0 0 42%;display:flex;justify-content:center}
.hero-img img{max-height:430px;filter:drop-shadow(0 24px 34px rgba(0,0,0,.35))}
/* page hero */
.page-hero{position:relative;background:linear-gradient(120deg,#0a2f55 0%,var(--acc) 70%,#0d4c86 100%);color:#fff;overflow:hidden}
.ph-glow{position:absolute;right:-80px;top:-120px;width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.16),transparent 65%)}
.ph-in{position:relative;display:flex;align-items:center;min-height:270px;gap:20px}
.ph-t{flex:1;padding:34px 0}
.crumbs{font-size:12.5px;color:#bcd4ea;margin-bottom:10px}
.crumbs a{color:#dcebfa}.crumbs i{margin:0 7px;font-style:normal;opacity:.6}
.ph-t h1{font-size:32px;line-height:1.35;margin-bottom:8px}
.ph-t p{color:#d7e6f5;font-size:15px;margin-bottom:16px}
.ph-btns{display:flex;gap:10px}
.ph-btns .btn{padding:9px 20px;font-size:14px}
.ph-img{flex:0 0 260px;display:flex;justify-content:center}
.ph-img img{max-height:210px;filter:drop-shadow(0 16px 22px rgba(0,0,0,.3))}
/* sections */
.sec{padding:62px 0}
.sec-alt{background:var(--bg)}
.sec-h{text-align:center;margin-bottom:16px}
.sec-h h2{font-size:30px;color:#0b2a4a;letter-spacing:1px}
.sec-h span{display:block;font-size:12px;letter-spacing:3px;color:#93a5b8;margin-top:4px}
.sec-h:after{content:"";display:block;width:46px;height:3px;background:var(--acc);margin:12px auto 0}
.sec-d{text-align:center;max-width:920px;margin:0 auto 34px;color:var(--mut)}
.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
/* cards */
.card,.cat-card{background:#fff;border:1px solid var(--line);border-radius:6px;overflow:hidden;transition:.2s}
.cat-card:hover,.pcard:hover,.acard:hover,.scard:hover,.ncard:hover{box-shadow:0 12px 26px rgba(11,42,74,.12);transform:translateY(-3px)}
.cat-card,.pcard,.acard,.scard,.ncard{transition:.2s;display:block}
.cc-img{position:relative;display:block;background:linear-gradient(180deg,#eef4fa,#f8fbfe);padding:18px;height:210px}
.cc-img img{height:100%;margin:0 auto;object-fit:contain}
.cc-tag{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(90deg,var(--acc),#0d4c86);color:#fff;font-size:15px;text-align:center;padding:7px 10px}
.cc-b{padding:16px 18px 18px}
.cc-b p{font-size:13.5px;color:var(--mut);min-height:44px}
.cc-b ul{list-style:none;margin:10px 0 8px;border-top:1px dashed var(--line);padding-top:8px}
.cc-b li a{font-size:13.5px;color:#2c3e50;display:block;padding:2px 0}
.cc-b li a:hover{color:var(--acc)}
.more{color:var(--acc);font-size:13px;font-weight:700}
/* product card */
.pcard{background:#fff;border:1px solid var(--line);border-radius:6px;overflow:hidden}
.pc-img{background:linear-gradient(180deg,#f1f6fb,#fbfdff);height:180px;display:flex;align-items:center;justify-content:center;padding:14px}
.pc-img img{max-height:150px;object-fit:contain}
.pc-b{padding:14px 16px 16px}
.pc-b h3{font-size:15px;line-height:1.45;min-height:44px}
.pc-b .spec{font-size:12.5px;color:var(--mut);margin:6px 0 8px}
/* about band */
.about-band{display:grid;grid-template-columns:1.25fr 1fr;gap:30px;align-items:center;background:linear-gradient(120deg,#0b2a4a,#0e4f86);color:#dce9f6;border-radius:8px;padding:34px 36px}
.ab-t p{margin-bottom:10px;font-size:14.5px;line-height:1.9}
.ab-cards{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.ab-c{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);padding:14px;border-radius:6px}
.ab-c b{display:block;font-size:17px}
.ab-c i{font-style:normal;font-size:12px;color:#a9c6e0;letter-spacing:1px}
/* news & article cards */
.news-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.ncard{display:flex;gap:14px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:16px}
.nc-date{flex:0 0 58px;text-align:center;background:var(--acc);color:#fff;border-radius:4px;padding:8px 0;height:fit-content}
.nc-date b{display:block;font-size:18px}.nc-date i{font-style:normal;font-size:11px;opacity:.85}
.nc-b h3{font-size:15px;line-height:1.5;margin-bottom:6px}
.nc-b p{font-size:13px;color:var(--mut);margin-bottom:8px}
.acard,.scard{background:#fff;border:1px solid var(--line);border-radius:6px;padding:22px}
.acard h3,.scard h3{font-size:17px;line-height:1.5;margin-bottom:8px;color:#0b2a4a}
.acard p,.scard p{font-size:13.5px;color:var(--mut);margin-bottom:10px}
.acard.big,.scard.big{padding:26px}
.s-num{display:inline-block;font-size:13px;font-weight:700;color:var(--acc);border:1px solid var(--acc);border-radius:2px;padding:1px 6px;margin-bottom:8px}
/* cta */
.cta-band{margin-top:44px;background:linear-gradient(120deg,var(--acc),#0d4c86);color:#fff;border-radius:8px;padding:26px 30px;display:flex;align-items:center;justify-content:space-between;gap:20px}
.cta-band h3{font-size:20px;margin-bottom:4px}
.cta-band p{font-size:13.5px;color:#d6e5f4}
/* product detail */
.pdetail{display:grid;grid-template-columns:1fr 300px;gap:30px;align-items:start}
.lead{font-size:16px;line-height:1.95;color:#334;margin-bottom:22px}
.h3{font-size:19px;color:#0b2a4a;margin:26px 0 10px;padding-left:12px;border-left:4px solid var(--acc)}
.feat-list{margin:0 0 8px 18px}
.feat-list li{margin:5px 0}
.spec-table{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0 12px}
.spec-table th,.spec-table td{border:1px solid var(--line);padding:9px 12px;text-align:left}
.spec-table tr:first-child th{background:#eef4fa;color:#0b2a4a}
.spec-table th{width:34%;background:#f8fafc;font-weight:600;color:#30475e}
.qa{border:1px solid var(--line);border-radius:6px;padding:14px 16px;margin-bottom:12px}
.qa h4{font-size:15px;color:#0b2a4a;margin-bottom:4px}
.qa p{font-size:14px;color:#41556a}
.side-card{border:1px solid var(--line);border-radius:8px;padding:20px;background:#f8fbfe;position:sticky;top:96px}
.side-card h4{font-size:17px;margin-bottom:8px;color:#0b2a4a}
.side-card p{font-size:13px;color:var(--mut);margin-bottom:10px}
.side-card .btn.ghost{color:var(--acc);border:1px solid var(--acc);background:#fff;font-weight:700}
.side-qr{width:150px;margin:12px auto 0}
/* contact */
.contact-grid{display:grid;grid-template-columns:1fr 1.15fr;gap:34px}
.cinfo p{border-bottom:1px dashed var(--line);padding:9px 0;font-size:14.5px}
.cinfo b{display:inline-block;width:120px;color:var(--mut);font-weight:400}
.qr-big{width:150px;margin-top:16px}
.form-box{border:1px solid var(--line);border-radius:8px;padding:24px;background:#f8fbfe}
.form-box h3{font-size:19px;margin-bottom:14px;color:#0b2a4a}
form input,form textarea{width:100%;border:1px solid var(--line);border-radius:4px;padding:10px 12px;font-size:14px;margin-bottom:12px;font-family:inherit;background:#fff}
.frow{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.form-tip{font-size:12.5px;color:var(--mut);margin-top:8px}
/* info grid */
.info-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:24px}
.info-grid div{border:1px solid var(--line);border-radius:6px;padding:14px}
.info-grid b{display:block;font-size:12px;color:var(--mut);font-weight:400}
.info-grid span{font-size:14.5px}
/* float */
.float{position:fixed;right:18px;bottom:70px;z-index:90;display:flex;flex-direction:column;gap:8px;opacity:0;pointer-events:none;transition:.25s}
.float.show{opacity:1;pointer-events:auto}
.fb-item{position:relative;width:56px;height:56px;background:var(--acc);color:#fff;border-radius:6px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;box-shadow:0 8px 18px rgba(11,42,74,.25)}
.fb-item em{font-style:normal}
.fb-ico{font-size:18px;line-height:1}
.fb-qr{display:none;position:absolute;right:66px;top:-10px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px;box-shadow:0 10px 26px rgba(0,0,0,.15);text-align:center}
.fb-qr img{width:130px}.fb-qr p{font-size:12px;color:#243447}
.fb-wx:hover .fb-qr{display:block}
/* footer */
.ftr{background:#0b2440;color:#a9c0d6;margin-top:20px;padding:48px 0 0}
.ftr-grid{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:26px;padding-bottom:30px}
.fcol h4{color:#fff;font-size:16px;margin-bottom:12px}
.fcol a{display:block;font-size:13.5px;padding:3px 0;color:#a9c0d6}
.fcol a:hover{color:#fff}
.fcol-c p{font-size:13px;margin-bottom:6px;line-height:1.7}
.fqr{display:flex;align-items:center;gap:10px;margin-top:12px}
.fqr img{width:88px;background:#fff;padding:4px;border-radius:4px}
.fqr span{font-size:12px}
.idx{display:flex;flex-wrap:wrap;gap:8px;border-top:1px solid rgba(255,255,255,.12);padding:14px 20px;font-size:12.5px}
.idx a{color:#7fb6e8}
.cp{border-top:1px solid rgba(255,255,255,.08);padding:12px 20px 22px;font-size:12px;color:#7f96ad}
/* responsive */
@media (max-width:1100px){.grid4{grid-template-columns:repeat(2,1fr)}.hero-img{flex-basis:36%}.hero h1{font-size:36px}}
@media (max-width:900px){.nav{display:none}.hero-in{flex-direction:column;text-align:center}.hero-img{display:none}.hero-kv{justify-content:center;flex-wrap:wrap;gap:18px}
.grid3,.grid2,.news-grid,.contact-grid,.pdetail,.about-band,.ftr-grid{grid-template-columns:1fr}.ph-img{display:none}.pdetail .side-card{position:static}}
@media (max-width:640px){.grid4{grid-template-columns:1fr}.hero h1{font-size:30px}.sec{padding:42px 0}.tb-in span:first-child{display:none}.cta-band{flex-direction:column;text-align:center}.info-grid{grid-template-columns:1fr}.frow{grid-template-columns:1fr}.float{right:8px;bottom:12px}.fb-item{width:46px;height:46px}}
"""

if __name__ == "__main__":
    main()
