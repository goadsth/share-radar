import { sourceClass, sourceTagColor } from '../api';

/**
 * 单个数据源面板：标题栏 + 内容区
 * props: { source, live, updated, children }
 */
export default function BoardPanel({ source, live, updated, children }) {
  return (
    <div className={`card ${sourceClass(source)} flex flex-col overflow-hidden`}>
      {/* 标题栏 */}
      <div className="flex items-center justify-between px-3 py-2 border-b border-radar-border bg-radar-hover/30">
        <div className="flex items-center gap-2">
          <span className={`text-xs px-1.5 py-0.5 rounded ${sourceTagColor(source)} font-medium`}>
            {source}
          </span>
          {live ? (
            <span className="flex items-center gap-1 text-[10px] text-radar-up">
              <span className="w-1 h-1 rounded-full bg-radar-up live-dot" />
              实时
            </span>
          ) : (
            <span className="text-[10px] text-radar-muted">缓存</span>
          )}
        </div>
        {updated && (
          <span className="text-[10px] text-radar-muted font-mono">
            {new Date(updated * 1000).toLocaleTimeString('zh-CN', { hour12: false })}
          </span>
        )}
      </div>
      {/* 内容区 */}
      <div className="flex-1 p-2">{children}</div>
    </div>
  );
}
