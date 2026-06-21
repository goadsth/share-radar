import { fmtPct, colorClass } from '../api';

/**
 * 市场概览：主线判断 + 情绪温度计 + 覆盖源 + 自选数
 */
export default function MarketOverview({ sentiment, sources, watchlist, summary }) {
  // 情绪温度计颜色
  const tempColor =
    sentiment >= 70 ? 'text-radar-up' : sentiment >= 40 ? 'text-radar-warm' : 'text-radar-down';

  return (
    <div className="flex items-center gap-6 px-5 py-3 bg-radar-card border-b border-radar-border text-sm">
      {/* 主线判断 */}
      <div className="flex items-center gap-2">
        <span className="text-radar-muted">主线</span>
        <span className="text-radar-text font-medium">{summary || '数据加载中…'}</span>
      </div>

      <div className="h-4 w-px bg-radar-border" />

      {/* 情绪温度计 */}
      <div className="flex items-center gap-2">
        <span className="text-radar-muted">情绪温度</span>
        <span className={`font-mono font-bold ${tempColor}`}>
          {sentiment > 0 ? sentiment : '--'}
        </span>
        <span className="text-xs text-radar-muted">
          {sentiment >= 70 ? '强势但分化' : sentiment >= 40 ? '中性' : '偏弱'}
        </span>
      </div>

      <div className="h-4 w-px bg-radar-border" />

      {/* 覆盖源 */}
      <div className="flex items-center gap-2">
        <span className="text-radar-muted">覆盖源</span>
        <span className="font-mono text-radar-accent font-bold">{sources}</span>
      </div>

      <div className="h-4 w-px bg-radar-border" />

      {/* 自选 */}
      <div className="flex items-center gap-2">
        <span className="text-radar-muted">自选</span>
        <span className="font-mono text-radar-text font-bold">{watchlist}</span>
      </div>

      <div className="flex-1" />

      {/* 实时标记 */}
      <div className="flex items-center gap-1.5">
        <span className="w-1.5 h-1.5 rounded-full bg-radar-up live-dot" />
        <span className="text-xs text-radar-muted">实时</span>
      </div>
    </div>
  );
}
