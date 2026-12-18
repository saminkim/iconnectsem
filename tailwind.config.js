module.exports = {
  content: ['./site/**/*.html','./src/app.js'],
  theme:  {
        extend: {
          fontFamily: {
            serif: ['"Newsreader"', 'Georgia', 'serif'],
            sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
          },
          colors: {
            canvas: '#F7FAFE',
            mist: '#EDF4FC',
            powder: '#DCEBFA',
            skyline: '#C8DFF6',
            cornflower: '#5B8EC9',
            cornflowerHover: '#4478B5',
            ink: '#162944',
            steel: '#465E7B',
            muted: '#7A91AD',
            brandNavy: '#1B3252',
          },
          boxShadow: {
            'soft': '0 10px 30px -12px rgba(22, 41, 68, 0.07)',
            'soft-lg': '0 22px 48px -18px rgba(27, 50, 82, 0.11)',
          }
        }
      }
};
