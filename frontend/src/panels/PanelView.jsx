import { useEffect, useState, useCallback } from 'react';
import { fetchPanel } from '../api';
import BoardPanel from '../components/BoardPanel';
import {
  StockRow,
  ThemeRow,
  LimitUpRow,
  HotMoneyRow,
  CapitalFlowRow,
  NewsRow,
} from '../components/StockItems';

// 兜底 loading 行
function LoadingRows({ n = 6 }) {
  return (
    <div className="space-y-2 animate-pulse">
      {Array.from({ length: n }).map((_, i) => (
        <div key={i} className="h-8 bg-radar-border/50 rounded" />
      ))}
    </div>
  );
}

// 根据 panel key 渲染单条数据
function renderRow(panel, item) {
  switch (panel) {
    case 'hot_stocks':
      return <StockRow key={item.code} {...item} />;
    case 'themes':
      return <ThemeRow key={item.name} {...item} />;
    case 'limit_up':
      return <LimitUpRow key={item.code} {...item} />;
    case 'weekly_zt':
      // 一周涨停用 StockRow（zt_count 当热度展示）
      return (
        <StockRow
          key={item.code}
          rank={item.rank}
          name={`${item.name} · ${item.zt_count}次`}
          code={item.code}
          price={item.price}
          change_pct={item.change_pct}
        />
      );
    case 'hot_money':
      return <HotMoneyRow key={item.code} {...item} />;
    case 'capital_flow':
      return <CapitalFlowRow key={item.code} {...item} />;
    case 'news':
      return <NewsRow key={item.title + item.time} {...item} />;
    default:
      return null;
  }
}

/**
 * 通用板块视图：拉取 /api/panels/{panel} 数据，按数据源分块展示
 * props: { panel, refreshKey }
 */
export default function PanelView({ panel, refreshKey }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetchPanel(panel);
      setData(result);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [panel]);

  useEffect(() => {
    load();
  }, [load, refreshKey]);

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 p-4">
        {['东方财富', '同花顺', '通达信', '海股吧'].map((s) => (
          <BoardPanel key={s} source={s} live={false}>
            <LoadingRows />
          </BoardPanel>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8 text-center text-radar-down text-sm">
        加载失败：{error}
        <button onClick={load} className="ml-3 text-radar-accent underline">
          重试
        </button>
      </div>
    );
  }

  const sources = data?.sources || [];
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 p-4">
      {sources.map((src) => (
        <BoardPanel key={src.source} source={src.source} live={src.live} updated={src.updated}>
          {src.data && src.data.length > 0 ? (
            <div className="space-y-0.5">
              {src.data.map((item) => renderRow(panel, item))}
            </div>
          ) : (
            <div className="py-8 text-center text-xs text-radar-muted">暂无数据</div>
          )}
        </BoardPanel>
      ))}
    </div>
  );
}
