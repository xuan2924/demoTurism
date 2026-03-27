/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Editorial Color Palette
        'editorial': {
          'primary': '#F9F7F2',
          'secondary': '#FAFAFA',
          'card': '#FFFFFF',
        },
        'text': {
          'primary': '#222222',
          'secondary': '#666666',
          'tertiary': '#999999',
        },
        'accent': {
          'sage': '#8E9775',
          'terracotta': '#B85C38',
          'beige': '#D4C5B9',
        },
        'border': {
          'light': '#E0E0E0',
          'medium': '#CCCCCC',
        },
        // Legacy colors for compatibility
        'primary': '#8E9775',
        'success': '#67C23A',
        'warning': '#E6A23C',
        'danger': '#F56C6C',
        'info': '#909399',
      },
      fontFamily: {
        'primary': ['Inter', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', 'sans-serif'],
        'serif': ['Georgia', '"Times New Roman"', 'serif'],
      },
      fontSize: {
        'xs': ['0.75rem', { lineHeight: '1.5' }],
        'sm': ['0.875rem', { lineHeight: '1.5' }],
        'base': ['1rem', { lineHeight: '1.6' }],
        'lg': ['1.125rem', { lineHeight: '1.6' }],
        'xl': ['1.25rem', { lineHeight: '1.6' }],
        '2xl': ['1.5rem', { lineHeight: '1.25' }],
        '3xl': ['2rem', { lineHeight: '1.25' }],
        '4xl': ['2.5rem', { lineHeight: '1.25' }],
        '5xl': ['3rem', { lineHeight: '1.25' }],
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '128': '32rem',
      },
      borderRadius: {
        'xl': '12px',
        '2xl': '16px',
      },
      boxShadow: {
        'editorial': '0 1px 3px rgba(0, 0, 0, 0.08)',
        'editorial-hover': '0 4px 12px rgba(0, 0, 0, 0.08)',
        'subtle': '0 1px 2px rgba(0, 0, 0, 0.04)',
      },
      maxWidth: {
        'content': '48rem', // 768px
        'container': '80rem', // 1280px
      },
      screens: {
        'tablet': '768px',
        'desktop': '1024px',
        'large': '1280px',
        'xlarge': '1440px',
      },
      letterSpacing: {
        'tight': '-0.02em',
        'tighter': '-0.01em',
        'wide': '0.05em',
      },
      animation: {
        'fade-in-up': 'fadeInUp 0.6s ease-out',
      },
      keyframes: {
        fadeInUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        }
      }
    },
  },
  plugins: [],
}
