# -*- coding: utf-8 -*-
"""每日自动发文（GitHub Actions 调用）
用法: python3 tools/daily_publish.py [--count 10] [--dry-run]
流程: 取题(extra_news 已有 + 按产品×角度合成) → 写 tools/extra_news.json → 重建(gen.py)
      → 提交推送 → IndexNow 推送新 URL
"""
import os, sys, json, random, datetime, subprocess, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, ROOT)
from sitecfg import SITE  # noqa

DOMAIN = "https://" + SITE["domain"]
EN = SITE.get("lang") == "en"

ANGLES_ZH = ["选型要点", "常见问题", "应用场景解析", "维护与保养", "参数解读", "验收与调试", "与同类产品对比", "故障排查"]
ANGLES_EN = ["Selection Guide", "Common Questions", "Application Notes", "Maintenance Tips", "Specification Explained",
             "Commissioning and Testing", "Comparison Guide", "Troubleshooting"]


def load(p, d=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def subjects():
    out = []
    for c in SITE["cats"]:
        out.append(c["en"] if EN else c["zh"])
        for p in c["prods"]:
            out.append(p["en"] if EN else p["zh"])
    return out


def synth(n, existing, date_s):
    subj = subjects()
    out = []
    tries = 0
    while len(out) < n and tries < 400:
        tries += 1
        s = random.choice(subj)
        a = random.choice(ANGLES_EN if EN else ANGLES_ZH)
        if EN:
            title = f"{s}: {a}"
            summ = f"{s} — {a.lower()} for airport, MRO and aircraft manufacturing ground power. Nenghua configures voltage, current and connectors per aircraft type; send your requirement for a quotation."
        else:
            title = f"{s}{a}"
            summ = f"{s}的{a}：面向机场机务、通航、维修厂与飞机制造工位，济南能华按机型配置电压、电流与接口，提供选型计算与报价支持。"
        if any(x[2] == title for x in existing + out):
            continue
        out.append([f"a{date_s.replace('-', '')}{len(existing) + len(out) + 1}", date_s[5:], title, summ])
    return out


def main():
    dry = "--dry-run" in sys.argv
    n = 10
    for i, a in enumerate(sys.argv):
        if a == "--count" and i + 1 < len(sys.argv):
            n = int(sys.argv[i + 1])
    p = os.path.join(TOOLS, "extra_news.json")
    news = load(p, [])
    today = datetime.date.today().isoformat()
    new = synth(n, news, today)
    if dry:
        for x in new:
            print("dry:", x[2])
        return
    news = new + news
    json.dump(news, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, "gen.py"], cwd=ROOT, check=True)
    if os.path.isdir(os.path.join(ROOT, ".git")):
        subprocess.call(["git", "add", "-A"], cwd=ROOT)
        subprocess.call(["git", "-c", "user.name=nh-bot", "-c", "user.email=bot@nhpwr.com", "commit", "-m",
                         "daily news %s (+%d)" % (today, len(new))], cwd=ROOT)
        subprocess.call(["git", "push", "origin", "HEAD:main"], cwd=ROOT)
    key = os.environ.get("INDEXNOW_KEY", "")
    if key:
        try:
            urls = [f"{DOMAIN}/news/{x[0]}.html" for x in new] + [f"{DOMAIN}/news.html", f"{DOMAIN}/sitemap.xml"]
            host = DOMAIN.split("//")[1]
            req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                         data=json.dumps({"host": host, "key": key, "keyLocation": f"{DOMAIN}/{key}.txt",
                                                          "urlList": urls}).encode(),
                                         headers={"Content-Type": "application/json; charset=utf-8"})
            print("indexnow:", urllib.request.urlopen(req, timeout=20).status)
        except Exception as e:
            print("indexnow fail:", e)


if __name__ == "__main__":
    main()
