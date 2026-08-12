import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        aurora: {
          violet: "#8b5cf6",
          indigo: "#6366f1",
          cyan: "#06b6d4",
          emerald: "#10b981",
          pink: "#ec4899",
          dark: "#030712",
        },
      },
      animation: {
        "aurora-mesh": "auroraMesh 18s ease infinite alternate",
        "aurora-gradient": "auroraGradient 8s ease infinite alternate",
        "pulse-slow": "pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        shimmer: "shimmer 2.5s infinite linear",
      },
      keyframes: {
        auroraMesh: {
          "0%": { transform: "translate(0%, 0%) rotate(0deg) scale(1)" },
          "50%": { transform: "translate(10%, 15%) rotate(90deg) scale(1.2)" },
          "100%": { transform: "translate(-10%, -10%) rotate(180deg) scale(1)" },
        },
        auroraGradient: {
          "0%": { backgroundPosition: "0% 50%" },
          "50%": { backgroundPosition: "100% 50%" },
          "100%": { backgroundPosition: "0% 50%" },
        },
        shimmer: {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
