module.exports = {
  content: ['./site/**/*.html', './src/app.js', './src/admin.js', './lib/**/*.js'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Inter Tight"', 'Inter', 'system-ui', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        paper: '#F7F6F2',
        card: '#FFFFFF',
        ink: '#0E0E10',
        mute: '#5E5E66',
        dim: '#8C8C93',
        accent: '#2F6FE0',
        accentSoft: '#E7EEFC',
        night: '#0B0B0C',
        nightRaised: '#17171A',
      },
      transitionTimingFunction: { silk: 'cubic-bezier(0.16, 1, 0.3, 1)' },
      maxWidth: { site: '84rem' },
    },
  },
};
