/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          DEFAULT: "#16130F",
          soft: "#241F19",
          line: "#3A342C",
        },
        flour: "#FCFAF5",
        paper: "#F3EEE3",
        "paper-dim": "#E9E2D2",
        ember: {
          DEFAULT: "#E8432F",
          deep: "#C22E1D",
          light: "#FDE4DF",
        },
        basil: {
          DEFAULT: "#2F8F4E",
          light: "#E3F3E7",
        },
        maroon: {
          DEFAULT: "#8C3A2B",
          light: "#F3E4E0",
        },
        saffron: {
          DEFAULT: "#F2A93B",
          light: "#FDF1DC",
        },
        slate: {
          ink: "#2B2621",
          muted: "#6B6255",
          faint: "#9A917F",
        },
      },
      fontFamily: {
        display: ["'Fraunces'", "serif"],
        body: ["'Plus Jakarta Sans'", "sans-serif"],
        mono: ["'Space Mono'", "monospace"],
      },
      borderRadius: {
        xl2: "1.1rem",
      },
      boxShadow: {
        card: "0 1px 2px rgba(22,19,15,0.04), 0 8px 24px -12px rgba(22,19,15,0.18)",
        lift: "0 4px 10px rgba(22,19,15,0.06), 0 16px 40px -16px rgba(22,19,15,0.28)",
      },
      backgroundImage: {
        grain: "radial-gradient(circle at 1px 1px, rgba(255,255,255,0.06) 1px, transparent 0)",
      },
      keyframes: {
        "ticket-in": {
          "0%": { opacity: 0, transform: "translateY(6px) rotate(0deg)" },
          "100%": { opacity: 1, transform: "translateY(0) rotate(var(--tilt, 0deg))" },
        },
      },
      animation: {
        "ticket-in": "ticket-in 0.35s ease-out both",
      },
    },
  },
  plugins: [],
};
