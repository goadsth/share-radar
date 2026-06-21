# Share Radar · 多源热股与题材雷达

复刻"Share Radar"股票雷达仪表盘的本地版本，深色主题，8 大板块，免费公开数据源。

## 线上预览

待部署到域名 `rader.goadsth.top` 后访问。

## 本地运行

### 环境要求

- Python 3.9+
- Node.js 18+
- npm 9+

### 一键启动

```bash
cd share-radar
./dev.sh
```

启动后：
- 📊 前端界面：http://localhost:5173
- 🔌 后端 API：http://127.0.0.1:8000
- 📖 API 文档：http://127.0.0.1:8000/docs

按 `Ctrl+C` 停止所有服务。

### 手动启动

```bash
# 后端
cd backend
pip3 install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端（新终端）
cd frontend
npm install
npm run dev
```

## 项目结构

```
share-radar/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置（缓存TTL、数据源、板块映射）
│   │   ├── cache.py             # SQLite + 内存 TTL 缓存
│   │   ├── scheduler.py         # 定时任务（盘中刷新/盘后快照）
│   │   ├── api/
│   │   │   └── panels.py        # 统一 API 路由 /api/panels/{panel}
│   │   ├── adapters/            # 8 个数据适配器（带降级和 mock）
│   │   │   ├── hot_stocks.py    # 平台热股（东财人气榜）
│   │   │   ├── themes.py        # 热门题材（东财概念板块）
│   │   │   ├── limit_up.py      # 连板天梯（东财涨停池）
│   │   │   ├── weekly_zt.py     # 一周涨停（东财强势股）
│   │   │   ├── hot_money.py     # 游资雷达（东财龙虎榜）
│   │   │   ├── capital_flow.py  # 资金异动（东财资金流）
│   │   │   ├── news.py          # 快讯舆情（财联社）
│   │   │   └── quote.py         # 实时行情（腾讯/新浪）
│   │   ├── akshare_client.py    # akshare 异步封装
│   │   ├── http_client.py       # httpx 异步客户端
│   │   └── fallback.py          # mock 降级数据
│   ├── data/                    # SQLite 数据库（自动生成）
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # 主框架（标签栏 + 板块切换）
│   │   ├── api.js               # API 请求 + 格式化工具
│   │   ├── components/
│   │   │   ├── Header.jsx       # 顶栏
│   │   │   ├── MarketOverview.jsx # 情绪温度/主线
│   │   │   ├── BoardPanel.jsx   # 数据源面板
│   │   │   └── StockItems.jsx   # 各类行组件
│   │   └── panels/
│   │       ├── PanelView.jsx    # 通用板块视图
│   │       └── WatchlistView.jsx # 自选关注（localStorage）
│   ├── index.html
│   ├── tailwind.config.js
│   └── vite.config.js
├── dev.sh                       # 一键启动脚本
└── README.md
```

## 8 大板块

| 板块 | 数据源 | 说明 |
|------|--------|------|
| 平台热股 | 东方财富人气榜 | 多源聚合，按热度排名 |
| 热门题材 | 东方财富概念板块 | 涨幅 + 领涨股 |
| 连板天梯 | 东方财富涨停池 | 连板数排序 |
| 一周涨停 | 东方财富强势股 | 近期涨停统计 |
| 游资雷达 | 东方财富龙虎榜 | 游资席位 + 净买入 |
| 资金异动 | 东方财富资金流 | 主力净流入排名 |
| 快讯舆情 | 财联社电报 | 实时财经新闻 |
| 自选关注 | 腾讯/新浪实时行情 | localStorage 持久化，30秒刷新 |

## 数据策略

- **实时类**：个股行情走腾讯 `qt.gtimg.cn`（盘中 1 分钟缓存）
- **快照类**：榜单数据走 akshare（盘后 15:30 抓取，1 小时缓存）
- **降级机制**：每个适配器独立 try/except → 内存缓存 → SQLite 快照 → mock 数据
- 单个数据源失败不影响其他板块

## 部署（待执行）

需要您提供国内服务器信息后进行：

1. Docker Compose 容器化（后端 + 前端构建产物 + Nginx）
2. Nginx 反向代理 + 域名 `rader.goadsth.top` DNS 解析
3. Let's Encrypt HTTPS 证书

## 免责声明

本项目仅供学习交流使用，数据来源于公开免费接口，不构成任何投资建议。
