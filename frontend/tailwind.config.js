/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // 对齐截图深色主题
        radar: {
          bg: "#0d1117",
          card: "#161b22",
          border: "#21262d",
          hover: "#1c2128",
          muted: "#8b949e",
          text: "#e6edf3",
          up: "#f85149",      // A股涨红
          down: "#3fb950",    // A股跌绿
          accent: "#58a6ff",
          warm: "#f0883e",
        },
        source: {
          em: "#f85149",      // 东方财富 红
          ths: "#e5534b",     // 同花顺 红
          tdx: "#3fb950",     // 通达信 绿
          hgb: "#58a6ff",     // 海股吧 蓝
        },
      },
      fontFamily: {
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
