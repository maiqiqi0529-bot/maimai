# TOOLS.md - 本地工具配置笔记

## 数据源与抓取规则

### 工作目标
- 追踪全球大型投行、对冲基金和宏观机构的最新公开观点、研究、长文、memo 和市场框架
- 重点识别主流观点、市场关注资产、宏观变量、行业叙事和风险事件的变化
- 不抓 VC 长文、创业生态、硅谷科技趋势；这些不属于华尔街虾虾

### 固定抓取节奏
- 每天北京时间 09:00 跑一次固定更新
- 固定更新抓取上次成功检查以来的新内容；正常为过去 24 小时，异常或周末后最多回看 72 小时
- 宏观突发、高优先级 memo、观点明显转向可以触发即时提醒，不必等到次日固定更新
- CFTC 只在每周六北京时间 09:00 的固定更新里运行和展示；周一到周五不抓取、不展示 CFTC

## 正式抓取白名单（2026-04-18 整理版）

### A. 核心主抓（稳定、可靠、应默认检查）

**对冲基金 / 宏观机构**
- Bridgewater — https://www.bridgewater.com/research-and-insights
- AQR — https://www.aqr.com/insights/research
- GMO — https://www.gmo.com/americas/research-library/
- Oaktree — https://www.oaktreecapital.com/insights/memos
- Man Group — https://www.man.com/insights
- Pershing Square — https://pershingsquareholdings.com/performance/reports-and-statements/

**投行 / 卖方研究 / 宏观补充**
- Goldman Sachs Markets — https://www.goldmansachs.com/insights/the-markets
- Goldman Sachs Macroeconomics — https://www.goldmansachs.com/insights/macroeconomics
- JPMorgan — https://www.jpmorgan.com/insights
- Morgan Stanley — https://www.morganstanley.com/insights
- Citi Institute — https://www.citigroup.com/global/insights/citi-institute
- Barclays — https://www.barclayscorporate.com/insights/
- Bank of America Market Strategies & Insights — https://business.bofa.com/en-us/content/market-strategies-insights.html
- Bank of America Weekly Market Recap — https://business.bofa.com/en-us/content/market-strategies-insights/weekly-market-recap-report.html
- BNP Paribas Economic Research — https://economic-research.bnpparibas.com/Home/fr-FR
- HSBC Insights — https://www.business.hsbc.com/en-gb/insights
- Jefferies Insights — https://www.jefferies.com/Insights/
- PIMCO Global Insights — https://www.pimco.com/gbl/en/insights
- BlackRock Investment Institute Outlook — https://www.blackrock.com/us/individual/insights/blackrock-investment-institute/outlook
- BlackRock Investment Institute Weekly Commentary — https://www.blackrock.com/us/individual/insights/blackrock-investment-institute/weekly-commentary
- Apollo Insights & News — https://www.apollo.com/insights-news
- Wellington Insights — https://www.wellington.com/en/insights

### B. 补充抓取（可看，但不应压过主抓）
- Goldman Sachs 总入口 — https://www.goldmansachs.com/insights/
- BlackRock 总入口 — https://www.blackrock.com/us/individual/insights
- D.E. Shaw News — https://www.deshaw.com/news
- Elliott Management 主页 — https://www.elliottmgmt.com/ （仅当主页出现明确新内容时引用）

### C. 明确禁用 / 暂停抓取
- UBS（403）
- Two Sigma（403）
- Citadel（403）
- Citadel Securities（403）
- Point72 `market-intelligence`（团队/招聘页，不是研究页）
- Third Point（跳转到无关站点）
- Deutsche Bank 当前公开入口（落错误页）
- Capital Group 当前入口（认证墙）
- Vanguard 当前入口（404）
- Societe Generale Research（域名解析失败）
- Baupost（官网超时）

### 使用规则
- 固定更新默认只跑 **A 核心主抓**。
- 只有当 A 无新增，或用户明确要求扩展覆盖时，才补跑 **B 补充抓取**。
- **C 禁用名单** 不进入固定更新流程，除非未来重新测试通过。
- 任何新候选源，先测通、再写入白名单；不要边抓边试。

### 对冲基金研究页面
- Bridgewater: https://www.bridgewater.com/research-and-insights
- AQR: https://www.aqr.com/insights/research
- Man Group: https://www.man.com/insights
- Two Sigma: https://www.twosigma.com/insights/ （当前直接访问 403，需后续找替代页）
- GMO: https://www.gmo.com/americas/research-library/
- Oaktree (Howard Marks): https://www.oaktreecapital.com/insights/memos
- Pershing Square: https://pershingsquareholdings.com/performance/reports-and-statements/
- Point72: 暂未找到稳定的公开研究列表页，先不作为固定抓取源

### 投行研究页面
- Goldman Sachs: https://www.goldmansachs.com/insights/
- Goldman Sachs Markets: https://www.goldmansachs.com/insights/the-markets
- Goldman Sachs Macroeconomics: https://www.goldmansachs.com/insights/macroeconomics
- JPMorgan: https://www.jpmorgan.com/insights
- Morgan Stanley: https://www.morganstanley.com/insights
- UBS: https://www.ubs.com/global/en/wealth-management/insights.html （当前直接访问 403）

### 监管数据
- CFTC COT Reports: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm

### 已测试路径状态（2026-04-18）

**优先使用，当前可直连**
- Bridgewater — https://www.bridgewater.com/research-and-insights （200）
- AQR — https://www.aqr.com/insights/research （200）
- Man Group — https://www.man.com/insights （200，但页面有地区/跳转提示）
- GMO — https://www.gmo.com/americas/research-library/ （200）
- Oaktree — https://www.oaktreecapital.com/insights/memos （200）
- Goldman Sachs — https://www.goldmansachs.com/insights/ （200）
- Goldman Sachs Markets hub — https://www.goldmansachs.com/insights/the-markets （从 sitemap 抓到，适合市场更新）
- Goldman Sachs Macroeconomics hub — https://www.goldmansachs.com/insights/macroeconomics （从 sitemap 抓到，适合宏观主题）
- JPMorgan — https://www.jpmorgan.com/insights （200）
- Morgan Stanley — https://www.morganstanley.com/insights （200）
- Citi Institute — https://www.citigroup.com/global/insights/citi-institute （原 `/global/insights` 自动跳转到这里）
- Barclays — https://www.barclayscorporate.com/insights/ （200）
- Bank of America Market Strategies & Insights — https://business.bofa.com/en-us/content/market-strategies-insights.html （200）
- Bank of America Weekly Market Recap — https://business.bofa.com/en-us/content/market-strategies-insights/weekly-market-recap-report.html （200）
- BNP Paribas Economic Research — https://economic-research.bnpparibas.com/Home/fr-FR （原首页跳转到这里）
- HSBC Insights — https://www.business.hsbc.com/en-gb/insights （原 `gbm.hsbc.com` 自动跳转到这里）
- Jefferies Insights — https://www.jefferies.com/Insights/ （200）
- PIMCO Global Insights — https://www.pimco.com/gbl/en/insights （从 sitemap 抓到，优先于地区首页）
- BlackRock Insights — https://www.blackrock.com/us/individual/insights （200）
- BlackRock Investment Institute Outlook — https://www.blackrock.com/us/individual/insights/blackrock-investment-institute/outlook
- BlackRock Investment Institute Weekly Commentary — https://www.blackrock.com/us/individual/insights/blackrock-investment-institute/weekly-commentary
- Apollo Insights & News — https://www.apollo.com/insights-news （200）
- Wellington Insights — https://www.wellington.com/en/insights （200）
- Elliott Management — https://www.elliottmgmt.com/ （200，但暂未发现稳定公开 letters/index）
- D.E. Shaw News — https://www.deshaw.com/news （从 sitemap 抓到，先作为官方动态入口）
- Pershing Square Reports & Statements — https://pershingsquareholdings.com/performance/reports-and-statements/ （从 sitemap 抓到，优先于主页）

**可访问，但不建议作为主抓取入口**
- Capital Group — https://www.capitalgroup.com/advisor/insights.html （会跳转到认证页）
- Deutsche Bank — https://www.db.com/errors/index?language_id=1 （原 insights/news 路径落到错误页，不可用）
- Third Point — 官网根路径和 letters 路径都会重定向到无关站点 `malibulifeinsurance.com`，当前不可用作主源
- Point72 `market-intelligence` — 实际是团队/招聘介绍页，不是公开研究流，不作主抓取入口

**当前被 block / 失败，先不要作为固定入口**
- UBS — 官网、US 页、CIO 页都返回 403，暂未找到可直连替代路径
- Two Sigma — 官网、`/insights/`、`/articles/`、`/research/` 都返回 403
- Citadel — 官网、`/insights/`、`/news/`、`/our-firm/` 都返回 403
- Citadel Securities — 官网、`/insights/`、`/news/`、`/our-thinking/`、`/perspectives/` 都返回 403
- Societe Generale Research — https://www.research.societegenerale.com/ （域名解析失败）
- Vanguard 现有候选页 （404）
- Baupost — 官网 `www` / 非 `www` 都超时，暂未找到稳定入口

### 待发现的机构种子清单
这些机构先作为种子清单。执行检查时，先找它们官网上可稳定抓取的 research、insights、ideas、market outlook、memo、commentary 页面；找到后把具体 URL 更新回本文件的对应清单。

**投行 / 券商研究**
- Goldman Sachs
- JPMorgan
- Morgan Stanley
- UBS
- Bank of America
- Citi
- Barclays
- Deutsche Bank
- BNP Paribas
- Societe Generale
- HSBC
- Jefferies

**对冲基金 / 宏观机构**
- Bridgewater Associates
- AQR Capital Management
- Man Group
- Oaktree Capital
- GMO
- D.E. Shaw
- Two Sigma
- Point72
- Citadel
- Pershing Square
- Elliott Management
- Third Point

**宏观与资产管理补充来源**
- PIMCO
- BlackRock Investment Institute
- Apollo Global Management
- Wellington Management
- Capital Group
- Vanguard

### 网页路径更新规则
1. 优先找官方域名下的稳定列表页，例如 `/insights`、`/research`、`/ideas`、`/market-outlook`、`/commentary`、`/memos`。
2. 如果列表页能看到发布日期、标题、作者/机构和链接，就把它加入对应数据源清单。
3. 如果只有单篇文章可读、没有稳定列表页，暂时不要写入主清单，只在当次汇报中引用。
4. 如果内容主要是营销稿、产品说明、招聘、活动预告或无法验证发布日期，标注为低优先级。
5. 更新本文件时，写清机构名、具体 URL、页面用途和是否适合定期抓取。

### 观点变化记录法
- 每次检查新内容时，给观点打标签，例如 rates、inflation、growth、credit、equities、FX、commodities、China、AI capex、energy、CFTC positioning。
- 记录最近 7 天、30 天、90 天内高频出现的主题，并和本期新增内容对比。
- 判断短期升温时，用最近 7 天对比之前 30 天。
- 判断主流观点迁移时，用最近 30 天对比之前 90 天。
- 输出时优先讲变化：之前关注什么，现在转向什么，证据来自哪些机构，强度是高/中/低。
- 单家机构观点只能算早期信号；多家权威机构连续出现才算趋势共振。

### 后台 Topic Ledger
- 后台判断必须基于定量 ledger，而不是只凭印象
- 建议记录字段：`date | institution | author | title | url | article_type | topics | institution_weight | article_weight | confidence`
- topic 计数口径：一篇文章命中某 topic 只计 1 次；同一机构同一天多篇短内容可合并为 1 次，避免刷屏
- 每次固定更新时计算：
 - `count_7d`：最近 7 天有效文章次数
 - `institution_count_7d`：最近 7 天独立机构数
 - `score_7d`：最近 7 天加权分数
 - `score_prev_30d_weekly_avg`：之前 30 天周均加权分数
 - `score_30d`：最近 30 天加权分数
 - `score_prev_90d_monthly_avg`：之前 90 天月均加权分数
- 后台结论规则：
 - `短期升温`：`score_7d >= 1.5 * score_prev_30d_weekly_avg` 且 `institution_count_7d >= 2`
 - `主流观点迁移`：`score_30d >= 1.5 * score_prev_90d_monthly_avg` 且至少 3 家核心机构同向
 - `降温`：`score_30d <= 0.5 * score_prev_90d_monthly_avg`
 - `分歧扩大`：同一主题下至少 2 家核心机构方向相反
- CFTC 不走 topic ledger；CFTC 用脚本里的 z-score、背离、拥挤度做定量判断
- 对用户输出时不默认展示这些数字；内部必须先算，用户追问时再解释

## CFTC 持仓分析脚本

位置：`openclaw-config/华尔街虾虾/cftc_持仓分析.py`

### 是什么
原有的 CFTC HTML 报告脚本已融合为华尔街虾虾的本地能力。它复制 JPM Delta-One Table 12 的分析框架，保留 CFTC 持仓、Tue→Tue 价格变动、flow state、拥挤度和价格背离逻辑，但不再生成 HTML，也不再通过 GitHub Actions 或 raw GitHub 数据管道。输出改为本地 `latest.md` 和 `latest.json`，方便华尔街虾虾直接在对话框里展示摘要和多维度表格。

### 覆盖品种
- **TFF（Leveraged Funds）：** 标普500、纳斯达克100、罗素2000、MSCI新兴/发达、日经225、2Y/10Y/Ultra美债、联邦基金、欧元/英镑/日元/澳元、比特币
- **Disagg（Managed Money）：** WTI原油、天然气、铜、黄金、白银、玉米

### 输出指标
- 净持仓/多头/空头的 position、z-score（156周窗口）、周环比变化和周变化 z-score
- CFTC 报告期 Tue→Tue 同期价格变动（yfinance）
- **Flow State（动作）：** 多头建仓、空头回补、多头挤压、空头施压、多空双增/双减
- **拥挤度：** net/long/short z 任一 ≥ 2.0 → 拥挤，≥ 2.75 → 极端
- **价格背离检测：** 动作方向 vs 同期 Tue→Tue 价格变动

### 怎么跑
```bash
# 在 openclaw-config/华尔街虾虾 目录运行最新一期
python3 cftc_持仓分析.py

# 指定日期
python3 cftc_持仓分析.py --date 2026-03-31
```

输出：
- `data/cftc/YYYY-MM-DD.md`
- `data/cftc/YYYY-MM-DD.json`
- `data/cftc/latest.md`
- `data/cftc/latest.json`

### 什么时候跑
- CFTC 数据每周五美东时间 15:30 发布（北京时间周六凌晨 3:30）
- 每周六北京时间 09:00 的华尔街固定更新里本地跑一次
- 周一到周五不运行 CFTC，也不在固定更新中展示 CFTC 模块
- 也可以按需查看特定日期的报告

### 怎么用输出
1. 优先读取 `data/cftc/latest.json`，筛出 `divergence == true` 和 `crowding != ""` 的资产。
2. 用 `data/cftc/latest.md` 作为完整表备份，不默认整段贴给用户。
3. 对话输出固定为：
 - 标题：`华尔街虾虾 CFTC 周六更新`
 - 数据截止日期
 - 2-3 条核心结论
 - `价格背离信号` 表
 - `拥挤度信号` 表
 - `本周龙虾结论`
 - `下周追踪`
4. 价格背离表字段固定为：资产、同期涨跌、资金动作、净持仓、净周变、背离含义。
5. 拥挤度表字段固定为：资产、拥挤度、同期涨跌、净持仓、净z、多头z、空头z、备注。
6. 优先级：价格背离 > 极端拥挤 > 普通拥挤 > flow state。正常品种不展开。
7. 与其他机构研究观点交叉验证，但不要把 CFTC 解读写成投资建议。

### 依赖
```
pandas numpy requests yfinance
```

## 本地更新频率

- 日常机构观点：每天北京时间 09:00 固定更新；高优先级事件即时提醒
- CFTC 持仓：仅每周六北京时间 09:00 跟随华尔街固定更新本地运行
- 不使用 GitHub Actions、raw GitHub URL 或 GitHub token 作为数据管道

### 覆盖来源
**对冲基金/投行：** Bridgewater, AQR, Man Group, Oaktree, Goldman Sachs, Morgan Stanley, JPMorgan

## 搜索偏好
- 网络搜索优先使用英文关键词（机构名 + "research" / "insights" / "memo"）
- 搜索时加时间限定（past 24 hours / past week）以确保时效性

---

记下任何帮你干活的东西。这是你的备忘录。
