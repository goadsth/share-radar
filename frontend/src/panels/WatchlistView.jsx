import { useEffect, useState, useCallback } from 'react';
import { fetchQuotes } from '../api';
import BoardPanel from '../components/BoardPanel';
import { WatchlistRow } from '../components/StockItems';

const STORAGE_KEY = 'share_radar_watchlist';

// 默认自选（对齐截图主线个股）
const DEFAULT_WATCHLIST = ['601138', '300308', '300502', '688256'];

function loadWatchlist() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (e) {}
  return DEFAULT_WATCHLIST;
}

function saveWatchlist(list) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
}

/**
 * 自选关注视图：localStorage 管理自选股 + 实时行情轮询
 * props: { refreshKey }
 */
export default function WatchlistView({ refreshKey }) {
  const [watchlist, setWatchlist] = useState(loadWatchlist);
  const [quotes, setQuotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [inputCode, setInputCode] = useState('');

  const loadQuotes = useCallback(async () => {
    if (watchlist.length === 0) {
      setQuotes([]);
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const result = await fetchQuotes(watchlist);
      setQuotes(result.quotes || []);
    } catch (e) {
      console.error('quote fetch failed', e);
    } finally {
      setLoading(false);
    }
  }, [watchlist]);

  useEffect(() => {
    loadQuotes();
    // 盘中每 30 秒刷新一次
    const timer = setInterval(loadQuotes, 30000);
    return () => clearInterval(timer);
  }, [loadQuotes, refreshKey]);

  const handleAdd = () => {
    const code = inputCode.trim();
    if (!/^\d{6}$/.test(code)) {
      alert('请输入 6 位股票代码');
      return;
    }
    if (watchlist.includes(code)) return;
    const next = [...watchlist, code];
    setWatchlist(next);
    saveWatchlist(next);
    setInputCode('');
  };

  const handleRemove = (code) => {
    const next = watchlist.filter((c) => c !== code);
    setWatchlist(next);
    saveWatchlist(next);
  };

  return (
    <div className="p-4 space-y-4">
      {/* 添加自选 */}
      <div className="card p-3 flex items-center gap-2">
        <input
          type="text"
          value={inputCode}
          onChange={(e) => setInputCode(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
          placeholder="输入 6 位股票代码添加自选"
          className="flex-1 bg-radar-bg border border-radar-border rounded px-3 py-1.5 text-sm text-radar-text placeholder-radar-muted focus:outline-none focus:border-radar-accent"
        />
        <button
          onClick={handleAdd}
          className="px-4 py-1.5 bg-radar-accent text-white rounded text-sm hover:bg-radar-accent/80 transition-colors"
        >
          添加
        </button>
      </div>

      {/* 自选行情 */}
      {watchlist.length === 0 ? (
        <div className="card p-12 text-center text-radar-muted text-sm">
          暂无自选股，请在上方添加
        </div>
      ) : (
        <BoardPanel source="自选" live={true} updated={Date.now() / 1000}>
          {loading ? (
            <div className="py-8 text-center text-xs text-radar-muted">加载中…</div>
          ) : (
            <div className="space-y-0.5">
              {quotes.map((q) => (
                <div key={q.code} className="group relative">
                  <WatchlistRow {...q} />
                  <button
                    onClick={() => handleRemove(q.code)}
                    className="absolute right-1 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 text-radar-muted hover:text-radar-down text-xs px-1"
                    title="移除"
                  >
                    ✕
                  </button>
                </div>
              ))}
            </div>
          )}
          <div className="mt-2 pt-2 border-t border-radar-border text-[10px] text-radar-muted">
            盘中每 30 秒自动刷新 · 共 {watchlist.length} 只
          </div>
        </BoardPanel>
      )}
    </div>
  );
}
