import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        wishes: {
          // ─── OFFICIAL WISH BRAND COLOR SYSTEM ───
          canvas: "#FFFFFF",
          pink: {
            DEFAULT: "#FF2E9B",
            hot: "#FF2E9B",
            soft: "#FE82DE",
            lace: "#FFD3EE",
            stripe: "#FFE4F5",
            deep: "#C81473",
          },
          cyan: {
            DEFAULT: "#00E5FF",
            deep: "#007A8C",
            soft: "#B5F7FF",
            pale: "#ECFDFF",
          },
          lime: {
            DEFAULT: "#CEFF05",
            deep: "#4E6300",
          },
          yellow: {
            DEFAULT: "#FFF96D",
            deep: "#7A6A00",
          },
          ink: {
            DEFAULT: "#1E1B18",
            soft: "#4A3B32",
            muted: "#6E5D53",
          },
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "var(--font-sans)", "cursive"],
        "display-vn": ["var(--font-display-vn)", "var(--font-sans)", "cursive"],
        sans: ["var(--font-sans)", "system-ui", "-apple-system", "sans-serif"],
      },
      boxShadow: {
        pink: "0 10px 30px -6px rgba(255, 46, 155, 0.28)",
        cyan: "0 10px 30px -6px rgba(0, 229, 255, 0.28)",
        editorial: "0 12px 36px -10px rgba(30, 27, 24, 0.08)",
        sticker: "0 6px 18px -4px rgba(255, 46, 155, 0.24)",
      },
      animation: {
        marquee: "marquee 32s linear infinite",
        fadeUp: "fadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards",
        scaleIn: "scaleIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1) forwards",
        floatGentle: "floatGentle 5s ease-in-out infinite",
      },
      keyframes: {
        marquee: {
          "0%": { transform: "translateX(0%)" },
          "100%": { transform: "translateX(-50%)" },
        },
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(22px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        scaleIn: {
          "0%": { opacity: "0", transform: "scale(0.92)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        floatGentle: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
