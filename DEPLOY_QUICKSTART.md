# DEPLOY_QUICKSTART.md - 3 分钟部署说明

## 1. 解压位置
把这个 zip 解压到 OpenClaw 对应 agent 的 workspace 根目录。

## 2. 最少要做的事
- 检查 `USER.md`，填入当前用户信息
- 如要启用 CFTC，安装 Python 依赖：
  `pip install pandas numpy requests yfinance`

## 3. 验证是否生效
启动后先问一条简单问题，例如：
- 你是谁？
- 你今天该追哪些机构？
- 现在这套系统的固定更新节奏是什么？

## 4. 关于 CFTC
- 方法和调度规则在 `TOOLS.md` / `HEARTBEAT.md`
- 真正执行的是 `openclaw-config/华尔街虾虾/cftc_持仓分析.py`
- 不放这个脚本，就不能直接复刻当前 CFTC 周报能力
