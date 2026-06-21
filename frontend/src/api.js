// 后端 API 请求封装
const BASE = '/api';

async function request(path) {
  const resp = await fetch(`${BASE}${path}`);
  if (!resp.ok) {
    throw new Error(`API ${path} 返回 ${resp.status}`);
  }
  return resp.json();
}

// 获取板块列表（标签栏）
export const fetchPanels = () => request('/panels');

// 获取某板块数据
export const fetchPanel = (panel) => request(`/panels/${panel}`);

// 批量获取实时行情
export const fetchQuotes = (codes) =>
  request(`/quote?codes=${codes.map((c) => c.trim()).filter(Boolean).join(',')}`);

// 格式化涨跌幅：返回带正负号、两位小数的字符串
export const fmtPct = (v) => {
  if (v === null || v === undefined || isNaN(v)) return '--';
  const sign = v > 0 ? '+' : '';
  return `${sign}${Number(v).toFixed(2)}%`;
};

// 格式化价格
export const fmtPrice = (v) => {
  if (v === null || v === undefined || isNaN(v)) return '--';
  return Number(v).toFixed(2);
};

// 格式化金额（亿元/万元）
export const fmtAmount = (v) => {
  if (!v || isNaN(v)) return '--';
  const abs = Math.abs(v);
  if (abs >= 1) return `${v.toFixed(2)}亿`;
  return `${(v * 10000).toFixed(0)}万`;
};

// 格式化时间戳为 HH:MM
export const fmtTime = (ts) => {
  if (!ts) return '';
  const d = new Date(ts * 1000);
  const hh = String(d.getHours()).padStart(2, '0');
  const mm = String(d.getMinutes()).padStart(2, '0');
  return `${hh}:${mm}`;
};

// 涨跌色 class（A 股：红涨绿跌）
export const colorClass = (v) => {
  if (v > 0) return 'val-up';
  if (v < 0) return 'val-down';
  return 'text-radar-muted';
};

// 数据源对应的样式 class
export const sourceClass = (source) => {
  const map = {
    东方财富: 'source-em',
    同花顺: 'source-ths',
    通达信: 'source-tdx',
    海股吧: 'source-hgb',
    财联社: 'source-em',
    新华财经: 'source-hgb',
  };
  return map[source] || 'source-em';
};

// 数据源对应的标签底色
export const sourceTagColor = (source) => {
  const map = {
    东方财富: 'bg-source-em/20 text-source-em',
    同花顺: 'bg-source-ths/20 text-source-ths',
    通达信: 'bg-source-tdx/20 text-source-tdx',
    海股吧: 'bg-source-hgb/20 text-source-hgb',
    财联社: 'bg-source-em/20 text-source-em',
    新华财经: 'bg-source-hgb/20 text-source-hgb',
  };
  return map[source] || 'bg-radar-accent/20 text-radar-accent';
};
