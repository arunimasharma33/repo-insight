/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        graphite: "#12141A",
        "graphite-raised": "#181B23",
        paper: "#EDEEF0",
        "paper-dim": "#9DA3AE",
        amber: "#E8A33D",
        "amber-dim": "#B9832F",
        teal: "#4FB6A8",
        coral: "#E8735A",
        slate: "#2A2E38",
        "slate-line": "#333947",
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      backgroundImage: {
        "grid-fade":
          "linear-gradient(180deg, rgba(18,20,26,0) 0%, #12141A 85%), radial-gradient(circle at 1px 1px, #242833 1px, transparent 0)",
      },
      backgroundSize: {
        grid: "100% 100%, 24px 24px",
      },
      keyframes: {
        dash: {
          to: { strokeDashoffset: "0" },
        },
        blink: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0" },
        },
        rise: {
          from: { opacity: "0", transform: "translateY(8px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        dash: "dash 2.4s ease-out forwards",
        blink: "blink 1s step-end infinite",
        rise: "rise 0.5s ease-out both",
      },
    },
  },
  plugins: [],
};
