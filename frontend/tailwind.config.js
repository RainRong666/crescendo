/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Hacker terminal dark theme - red variant
        bg: {
          primary: '#0a0808',
          secondary: '#120d0d',
          tertiary: '#1a1313',
          hover: '#241a1a',
          active: '#302222',
        },
        border: {
          light: '#2e1a1a',
          medium: '#3f2a2a',
        },
        accent: {
          primary: '#ff1a1a',
          secondary: '#ff6b35',
          warning: '#ff9500',
          danger: '#ff0040',
        },
        text: {
          dim: '#8a6a6a',
          mid: '#bfa0a0',
          bright: '#f0e0e0',
        },
        // shadcn compatibility tokens
        background: '#0a0808',
        foreground: '#f0e0e0',
        primary: {
          DEFAULT: '#ff1a1a',
          foreground: '#0a0808',
        },
        secondary: {
          DEFAULT: '#1a1313',
          foreground: '#f0e0e0',
        },
        muted: {
          DEFAULT: '#1a1313',
          foreground: '#8a6a6a',
        },
        accent: {
          DEFAULT: '#241a1a',
          foreground: '#f0e0e0',
        },
        popover: {
          DEFAULT: '#120d0d',
          foreground: '#f0e0e0',
        },
        destructive: {
          DEFAULT: '#ff0040',
          foreground: '#ffffff',
        },
        input: '#2e1a1a',
        ring: '#ff1a1a',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      boxShadow: {
        'neon-green': '0 0 10px rgba(255,26,26,0.25), 0 0 20px rgba(255,26,26,0.1)',
        'neon-green-strong': '0 0 15px rgba(255,26,26,0.35), 0 0 30px rgba(255,26,26,0.15)',
        'neon-cyan': '0 0 10px rgba(255,107,53,0.25), 0 0 20px rgba(255,107,53,0.1)',
        'neon-red': '0 0 10px rgba(255,0,64,0.3)',
      },
      keyframes: {
        'pulse-glow': {
          '0%, 100%': { opacity: '0.4' },
          '50%': { opacity: '1' },
        },
        'blink': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0' },
        },
      },
      animation: {
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
        'blink': 'blink 1s step-end infinite',
      },
    },
  },
  plugins: [],
}
