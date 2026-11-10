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
          // ─── PRIMARY BRAND COLORS (from 30%.pptx Slide 25-26) ───
          magenta: {
            DEFAULT: "#ED3995",
            light: "#FE82DE",
            bright: "#FF2E9B",
            soft: "#E188B7",
            pale: "#EFB7E4",
          },
          sky: {
            DEFAULT: "#5ECAE7",
            light: "#A8E8F7",
            pale: "#DCF5FB",
          },
          yellow: {
            DEFAULT: "#FAF076",
            lime: "#CBDB2C",
            gold: "#F4D401",
          },
          mint: {
            DEFAULT: "#75C7A1",
            soft: "#B4E8CE",
            pale: "#E0F7ED",
          },
          orange: {
            DEFAULT: "#FFA530",
          },
          // ─── BACKGROUND & TEXT ───
          cream: {
            DEFAULT: "#FFF9F5",
            warm: "#FFF3E8",
            soft: "#FDFAF7",
          },
          brown: {
            DEFAULT: "#544013",
            dark: "#3A2A09",
            light: "#7A5C2A",
          },
          // ─── LEGACY (keep for compat) ───
          cherry: "#ED3995",
          chocolate: "#544013",
        },
      },
      fontFamily: {
        serif: ["var(--font-serif)", "Playfair Display", "Georgia", "serif"],
        display: ["var(--font-display)", "Fredoka", "Comfortaa", "sans-serif"],
        sans: ["var(--font-sans)", "Plus Jakarta Sans", "Inter", "sans-serif"],
      },
      boxShadow: {
        magenta: "0 10px 30px -5px rgba(237, 57, 149, 0.35)",
        sky: "0 10px 30px -5px rgba(94, 202, 231, 0.3)",
        yellow: "0 10px 30px -5px rgba(250, 240, 118, 0.4)",
        pastel: "0 10px 30px -5px rgba(237, 57, 149, 0.2)",
        dreamy: "0 20px 40px -10px rgba(94, 202, 231, 0.25)",
        floating: "0 25px 50px -12px rgba(84, 64, 19, 0.15)",
        innerGlow: "inset 0 2px 8px rgba(255, 255, 255, 0.8)",
        card: "0 4px 24px -4px rgba(237, 57, 149, 0.15), 0 1px 4px rgba(84,64,19,0.08)",
      },
      animation: {
        float: "float 6s ease-in-out infinite",
        floatSlow: "float 9s ease-in-out infinite",
        pulseSlow: "pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        spinSlow: "spin 20s linear infinite",
        shimmer: "shimmer 2s linear infinite",
        marquee: "marquee 28s linear infinite",
        fadeUp: "fadeUp 0.6s ease-out forwards",
        scaleIn: "scaleIn 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) forwards",
        bounceSoft: "bounceSoft 2s ease-in-out infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px) rotate(0deg)" },
          "50%": { transform: "translateY(-14px) rotate(1.5deg)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        marquee: {
          "0%": { transform: "translateX(0%)" },
          "100%": { transform: "translateX(-50%)" },
        },
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(28px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        scaleIn: {
          "0%": { opacity: "0", transform: "scale(0.85)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        bounceSoft: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
      backgroundImage: {
        "gradient-candy":
          "linear-gradient(135deg, #ED3995 0%, #5ECAE7 50%, #FAF076 100%)",
        "gradient-magenta":
          "linear-gradient(135deg, #FF2E9B 0%, #ED3995 50%, #EFB7E4 100%)",
        "gradient-sky":
          "linear-gradient(135deg, #5ECAE7 0%, #75C7A1 100%)",
        "gradient-warm":
          "linear-gradient(135deg, #FAF076 0%, #FFA530 100%)",
      },
    },
  },
  plugins: [],
};

export default config;
