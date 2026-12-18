module.exports = {
  content: ['./site/**/*.html', './src/app.js'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Inter Tight"', 'Inter', 'system-ui', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        night: '#0A0A0B',
        surface: '#121214',
        raised: '#1A1A1D',
        paper: '#F4F4F2',
        mute: '#A1A1A6',
        dim: '#6E6E73',
        accent: '#6EA8FF',
        accentDeep: '#3D7BE0',
      },
      transitionTimingFunction: {
        silk: 'cubic-bezier(0.16, 1, 0.3, 1)',
      },
      maxWidth: { site: '84rem' },
    },
  },
};
