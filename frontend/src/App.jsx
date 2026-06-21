import { useEffect, useState, useCallback } from 'react';
import Header from './components/Header';
import MarketOverview from './components/MarketOverview';
import PanelView from './panels/PanelView';
import WatchlistView from './panels/WatchlistView';

// 标签栏定义（对齐截图分类）
const TABS = [
  { key: 'hot_stocks', title: '平台热股' },
  { key: 'themes', title: '热门题材' },
  { key: 'limit_up', title: '连板天梯' },
  { key: 'weekly_zt', title: '一周涨停' },
  { key: 'hot_money', title: '游资雷达' },
  { key: 'capital_flow', title: '资金异动' },
  { key: 'news', title: '快讯舆情' },
  { key: 'watchlist', title: '自选关注' },
];

function App() {
  const [activeTab, setActiveTab] = useState('hot_stocks');
  const [refreshKey, setRefreshKey] = useState(0);
  const [loading, setLoading] = useState(false);
  const [watchlistCount, setWatchlistCount] = useState(0);
  const [lastUpdate, setLastUpdate] = useState('');

  const handleRefresh = useCallback(() => {
    setLoading(true);
    setRefreshKey((k) => k + 1);
    setLastUpdate(new Date().toLocaleTimeString('zh-CN', { hour12: false }));
    setTimeout(() => setLoading(false), 500);
  }, []);

  // 从 localStorage 读取自选数量
  useEffect(() => {
    const update = () => {
      try {
        const raw = localStorage.getItem('share_radar_watchlist');
        const list = raw ? JSON.parse(raw) : ['601138', '300308', '300502', '688256'];
        setWatchlistCount(list.length);
      } catch {
        setWatchlistCount(0);
      }
    };
    update();
    window.addEventListener('storage', update);
    return () => window.removeEventListener('storage', update);
  }, [activeTab]);

  return (
    <div className="min-h-screen bg-radar-bg flex flex-col">
      {/* 顶栏 */}
      <Header onRefresh={handleRefresh} loading={loading} lastUpdate={lastUpdate} />

      {/* 标签栏 */}
      <nav className="flex items-center gap-1 px-4 py-2 border-b border-radar-border bg-radar-card overflow-x-auto">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-3 py-1.5 rounded text-sm whitespace-nowrap transition-colors ${
              activeTab === tab.key
                ? 'bg-radar-up/20 text-radar-up font-medium'
                : 'text-radar-muted hover:text-radar-text hover:bg-radar-hover'
            }`}
          >
            {tab.title}
          </button>
        ))}
      </nav>

      {/* 市场概览 */}
      <MarketOverview
        sentiment={78}
        sources={7}
        watchlist={watchlistCount}
        summary="主线高位分歧，低位补涨活跃"
      />

      {/* 板块内容区 */}
      <main className="flex-1 overflow-auto">
        {activeTab === 'watchlist' ? (
          <WatchlistView refreshKey={refreshKey} />
        ) : (
          <PanelView panel={activeTab} refreshKey={refreshKey} />
        )}
      </main>

      {/* 底栏 */}
      <footer className="px-5 py-2 border-t border-radar-border bg-radar-card text-[10px] text-radar-muted flex justify-between">
        <span>Share Radar · 多源热股与题材雷达 · 数据仅供学习参考，不构成投资建议</span>
        <span>© 2026</span>
      </footer>
    </div>
  );
}

export default App;
