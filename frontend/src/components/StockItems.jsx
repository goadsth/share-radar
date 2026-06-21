import { fmtPct, fmtPrice, fmtAmount, colorClass } from '../api';

/**
 * 个股行（带序号 + 名称 + 价格 + 涨跌幅）
 * 用于：平台热股、资金异动、一周涨停
 */
export function StockRow({ rank, name, code, price, change_pct }) {
  return (
    <div className="flex items-center justify-between py-1.5 px-2 hover:bg-radar-hover rounded text-sm group">
      <div className="flex items-center gap-2 min-w-0">
        <span className="text-xs text-radar-muted font-mono w-5 text-right">{rank}</span>
        <div className="min-w-0">
          <div className="text-radar-text truncate group-hover:text-radar-accent transition-colors">
            {name}
          </div>
          <div className="text-[10px] text-radar-muted font-mono">{code}</div>
        </div>
      </div>
      <div className="text-right shrink-0">
        <div className={`font-mono ${colorClass(change_pct)}`}>{fmtPct(change_pct)}</div>
        {price !== undefined && (
          <div className="text-[10px] text-radar-muted font-mono">{fmtPrice(price)}</div>
        )}
      </div>
    </div>
  );
}

/**
 * 题材行（板块名 + 涨幅 + 领涨股）
 * 用于：热门题材
 */
export function ThemeRow({ rank, name, change_pct, leaders }) {
  return (
    <div className="py-1.5 px-2 hover:bg-radar-hover rounded">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-xs text-radar-muted font-mono w-5 text-right">{rank}</span>
          <span className="text-sm text-radar-text">{name}</span>
        </div>
        <span className={`font-mono text-sm ${colorClass(change_pct)}`}>
          {fmtPct(change_pct)}
        </span>
      </div>
      {leaders && leaders.length > 0 && (
        <div className="mt-1 ml-7 text-[10px] text-radar-muted">
          领涨：{leaders.join('、')}
        </div>
      )}
    </div>
  );
}

/**
 * 连板行（连板数 + 名称 + 价格）
 * 用于：连板天梯
 */
export function LimitUpRow({ rank, boards, name, code, price, change_pct }) {
  return (
    <div className="flex items-center justify-between py-1.5 px-2 hover:bg-radar-hover rounded">
      <div className="flex items-center gap-2">
        <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold font-mono ${
          boards >= 4 ? 'bg-radar-up/20 text-radar-up' :
          boards >= 2 ? 'bg-radar-warm/20 text-radar-warm' :
          'bg-radar-border text-radar-muted'
        }`}>
          {boards}板
        </span>
        <div>
          <div className="text-sm text-radar-text">{name}</div>
          <div className="text-[10px] text-radar-muted font-mono">{code}</div>
        </div>
      </div>
      <div className="text-right">
        <div className="font-mono text-sm val-up">{fmtPrice(price)}</div>
        <div className={`text-[10px] font-mono ${colorClass(change_pct)}`}>{fmtPct(change_pct)}</div>
      </div>
    </div>
  );
}

/**
 * 龙虎榜行（游资席位 + 净买入）
 * 用于：游资雷达
 */
export function HotMoneyRow({ rank, name, code, seat, net_buy }) {
  return (
    <div className="py-1.5 px-2 hover:bg-radar-hover rounded">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 min-w-0">
          <span className="text-xs text-radar-muted font-mono w-5 text-right">{rank}</span>
          <div className="min-w-0">
            <div className="text-sm text-radar-text truncate">{name}</div>
            <div className="text-[10px] text-radar-muted font-mono">{code}</div>
          </div>
        </div>
        <span className={`font-mono text-sm ${colorClass(net_buy)}`}>
          {net_buy > 0 ? '+' : ''}{fmtAmount(net_buy / 100)}
        </span>
      </div>
      {seat && (
        <div className="ml-7 mt-0.5 text-[10px] text-radar-accent">席位：{seat}</div>
      )}
    </div>
  );
}

/**
 * 资金异动行
 */
export function CapitalFlowRow({ rank, name, code, net_flow, change_pct }) {
  return (
    <div className="flex items-center justify-between py-1.5 px-2 hover:bg-radar-hover rounded">
      <div className="flex items-center gap-2 min-w-0">
        <span className="text-xs text-radar-muted font-mono w-5 text-right">{rank}</span>
        <div className="min-w-0">
          <div className="text-sm text-radar-text truncate">{name}</div>
          <div className="text-[10px] text-radar-muted font-mono">{code}</div>
        </div>
      </div>
      <div className="text-right shrink-0">
        <div className={`font-mono text-sm ${colorClass(net_flow)}`}>
          {net_flow > 0 ? '+' : ''}{fmtAmount(net_flow)}
        </div>
        <div className={`text-[10px] font-mono ${colorClass(change_pct)}`}>{fmtPct(change_pct)}</div>
      </div>
    </div>
  );
}

/**
 * 快讯行
 */
export function NewsRow({ title, source, time, important }) {
  return (
    <div className="py-2 px-2 hover:bg-radar-hover rounded border-b border-radar-border/50 last:border-0">
      <div className="flex items-start gap-2">
        {important && (
          <span className="text-[10px] px-1 py-0.5 rounded bg-radar-up/20 text-radar-up shrink-0 mt-0.5">
            重要
          </span>
        )}
        <span className="text-sm text-radar-text leading-relaxed flex-1">{title}</span>
      </div>
      <div className="flex items-center gap-2 mt-1 ml-1">
        <span className="text-[10px] text-radar-accent">{source}</span>
        {time && (
          <span className="text-[10px] text-radar-muted font-mono">
            {new Date(time * 1000).toLocaleTimeString('zh-CN', { hour12: false })}
          </span>
        )}
      </div>
    </div>
  );
}

/**
 * 自选行情行
 */
export function WatchlistRow({ name, code, price, change_pct, change, source }) {
  return (
    <div className="flex items-center justify-between py-2 px-3 hover:bg-radar-hover rounded">
      <div>
        <div className="text-sm text-radar-text">{name}</div>
        <div className="text-[10px] text-radar-muted font-mono">
          {code} · {source}
        </div>
      </div>
      <div className="text-right">
        <div className={`font-mono text-sm ${colorClass(change_pct)}`}>{fmtPrice(price)}</div>
        <div className={`text-[10px] font-mono ${colorClass(change_pct)}`}>
          {change > 0 ? '+' : ''}{fmtPrice(change)} ({fmtPct(change_pct)})
        </div>
      </div>
    </div>
  );
}
