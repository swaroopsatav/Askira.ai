/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      screens: {
        // Mobile portrait (320x480)
        'mobile-portrait': '320px',
        
        // Mobile landscape (480x320)
        'mobile-landscape': '480px',
        
        // Small tablet portrait (600x800)
        'small-tablet-portrait': '600px',
        
        // Small tablet landscape (800x600)
        'small-tablet-landscape': '800px',
        
        // Tablet portrait (768x1024)
        'tablet-portrait': '768px',
        
        // iPhone models (using min-width for these devices)
        // iPhone XR, 12, 12 Pro, 13, 13 Pro, 14, 14 Pro (390px width)
        'iphone-standard': '390px',
        
        // iPhone 15, 15 Pro, 16, 16 Pro (393px width)
        'iphone-newer': '393px',
      },
    },
  },
  plugins: [],
}