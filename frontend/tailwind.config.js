/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#6366f1',
          light: '#818cf8',
          dark: '#4f46e5',
        },
        dark: {
          bg: '#0a0e1a',
          card: '#141d35',
          border: 'rgba(99, 102, 241, 0.15)',
        }
      }
    },
  },
  plugins: [],
}
