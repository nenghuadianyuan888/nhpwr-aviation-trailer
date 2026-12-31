# 能华移动电源 — trailer.nhpwr.com

济南能华机电设备有限公司 · 航空电源站群第 4 站（中文站 + /en 英文目录）。

- 静态站生成器：`gen.py`（读取 `sitecfg.py`，输出到 `docs/`）
- 每日自动发文：`tools/daily_publish.py`（GitHub Actions 每天 00:20 生成 10 篇并重建、提交、IndexNow 推送）
- 每日自动外链：`tools/daily_backlink.py`（每天 09:50 向免登录目录站提交 + IndexNow 推送）
- SEO/GEO 自检：`tools/seo_audit.py`（push 与每周一自动运行）
- HTTPS 巡检：`.github/workflows/https-check.yml`（需在仓库 Variables 设置 `SITE_DOMAIN`）
- 部署：GitHub Pages（main 分支 /docs），CNAME = trailer.nhpwr.com
- 索引文件：`sitemap.xml` / `robots.txt` / `llms.txt` / `ai-index.json` / `rss.xml` / IndexNow key 文件
- 询盘：`contact.html` 表单经 FormSubmit.co 发送至 18766446695@163.com（首次需在邮箱点击激活）
- 域名：西部数码 DNS 添加 `CNAME` 记录，主机记录 `trailer` → `nenghuadianyuan.github.io`
