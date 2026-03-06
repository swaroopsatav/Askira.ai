module.exports = {
  presets: [
    ['@babel/preset-env', { 
      useBuiltIns: 'usage',
      corejs: '3.30',
      // Use browserslist from package.json
      targets: 'defaults',
    }],
    ['@babel/preset-react', { runtime: 'automatic' }]
  ],
};
