/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0a0a0a',
        surface: '#111111',
        surface2: '#1a1a1a',
        border: '#222222',
        accent: '#e8ff47',
        accent2: '#47ffb2',
        danger: '#ff4747',
        text: '#f0f0f0',
        muted: '#666666',
      },
      fontFamily: {
        mono: ['DM Mono', 'monospace'],
        display: ['Syne', 'sans-serif'],
      },
      animation: {
        fadeIn: 'fadeIn 0.2s ease',
        pulseSoft: 'pulseSoft 2s infinite',
        spinSlow: 'spin 0.8s linear infinite',
      },
      keyframes: {
        fadeIn: {
          from: { opacity: '0', transform: 'translateY(6px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        pulseSoft: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.4' },
        },
      },
    },
  },
  plugins: [],
};
