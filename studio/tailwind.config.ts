/** @type {import('tailwindcss').Config} */
import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx,mdx}",
    "./components/**/*.{ts,tsx}",
    "./hooks/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
    "./store/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Official Halo Studio palette — no deviations
        umbra: "#14110F",       // App background
        penumbra: "#1E1A17",   // Cards, panels, sidebar
        gold: "#E8B769",        // Primary accent — use sparingly
        corona: "#A9C4D1",      // Secondary accent — info, links
        parchment: "#F0EAE1",  // Primary text
        ash: "#8C8377",         // Secondary text
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      borderRadius: {
        DEFAULT: "0.75rem",   // xl
        lg: "1rem",           // 2xl
      },
      boxShadow: {
        card: "0 1px 3px rgba(0,0,0,0.35)",
        subtle: "0 1px 2px rgba(0,0,0,0.25)",
      },
      transitionDuration: {
        hover: "120ms",
        card: "160ms",
        sidebar: "180ms",
        modal: "200ms",
        page: "220ms",
        pipeline: "250ms",
      },
      animation: {
        "pulse-gold": "pulse-gold 2s ease-in-out infinite",
      },
      keyframes: {
        "pulse-gold": {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.6" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
