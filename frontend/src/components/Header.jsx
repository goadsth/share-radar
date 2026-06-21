import { useState } from 'react';

/**
 * 顶栏：Logo + 副标题 + 搜索框 + 刷新/暗色切换
 */
export default function Header({ onRefresh, loading, lastUpdate }) {
  const [spinning, setSpinning] = useState(false);
  const today = new Date().toISOString().slice(0, 10);

  const handleRefresh = () => {
    setSpinning(true);
    onRefresh?.();
    setTimeout(() => setSpinning(false), 600);
  };

  return (
    <header className="flex items-center justify-between px-5 py-3 border-b border-radar-border bg-radar-card">
      {/* Logo + 副标题 */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" className="text-radar-accent">
            <circle cx="12" cy="12" r="3" fill="currentColor" />
            <circle cx="12" cy="12" r="8" stroke="currentColor" strokeWidth="1.5" opacity="0.6" />
            <circle cx="12" cy="12" r="11" stroke="currentColor" strokeWidth="1" opacity="0.3" />
          </svg>
          <h1 className="text-base font-semibold text-radar-text">Share Radar</h1>
        </div>
        <span className="text-xs text-radar-muted hidden sm:inline">
          {today} · 多源热股与题材雷达
        </span>
      </div>

      {/* 搜索框 */}
      <div className="flex-1 max-w-md mx-6 hidden md:block">
        <div className="relative">
          <svg
            className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-radar-muted"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            placeholder="搜索股票/题材/信息源"
            className="w-full bg-radar-bg border border-radar-border rounded-md py-1.5 pl-9 pr-3 text-sm text-radar-text placeholder-radar-muted focus:outline-none focus:border-radar-accent"
          />
        </div>
      </div>

      {/* 右侧按钮 */}
      <div className="flex items-center gap-3">
        {lastUpdate && (
          <span className="text-xs text-radar-muted hidden lg:inline">
            更新于 {lastUpdate}
          </span>
        )}
        <button
          onClick={handleRefresh}
          disabled={loading}
          title="刷新数据"
          className="p-1.5 rounded hover:bg-radar-hover text-radar-muted hover:text-radar-text disabled:opacity-50"
        >
          <svg
            className={`w-4 h-4 ${spinning ? 'spin-once' : ''}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
        </button>
        <button
          title="深色模式"
          className="p-1.5 rounded hover:bg-radar-hover text-radar-muted hover:text-radar-text"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
          </svg>
        </button>
      </div>
    </header>
  );
}
