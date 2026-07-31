/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        'dark-bg': '#0f0f0f',
        'dark-surface': '#1a1a1a',
        'dark-border': '#2a2a2a',
        'dark-hover': '#222222',
        'dark-text': '#e0e0e0',
        'dark-text-muted': '#999999',
        'accent-teal': '#1f8f82',
        'accent-teal-light': '#228678',
      },
    },
  },
  plugins: [],
}
