/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['Fraunces', 'Georgia', 'serif'],
        mono: ['IBM Plex Mono', 'monospace'],
      },
      colors: {
        background: '#F1F2ED',
        surface: '#FFFFFF',
        alt: '#F6F7F3',
        border: '#DCDFE3',
        primary: '#1B1F2B',
        muted: '#6B7280',
        brass: '#B8862E',
        blue: '#3E63C2',
        sage: '#3F7A54',
        offline: '#9AA0AB',
      },
    },
  },
  plugins: [],
}
