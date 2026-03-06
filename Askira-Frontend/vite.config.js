import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import tailwindConfig from './tailwind.config.js';
import compression from 'vite-plugin-compression';
import { imagetools } from 'vite-imagetools';
import { visualizer } from 'rollup-plugin-visualizer';
import path from 'path';
import autoprefixer from 'autoprefixer';

export default defineConfig(({ mode }) => ({
  plugins: [
    react(),
    tailwindcss({ config: tailwindConfig }),
    compression({
      algorithm: 'brotli',
      ext: '.br',
      threshold: 1024,
      compressionOptions: { level: 11 },
    }),
    compression({
      algorithm: 'gzip',
      ext: '.gz',
      threshold: 1024,
      compressionOptions: { level: 9 },
    }),
    imagetools({
      defaultDirectives: new URLSearchParams([
        ['format', 'webp;avif;original'],
        ['quality', '80'],
        ['progressive', 'true'],
        ['width', 'auto'],
        ['height', 'auto'],
      ]),
    }),
    mode === 'analyze' &&
      visualizer({
        open: true,
        filename: 'dist/stats.html',
        gzipSize: true,
        brotliSize: true,
      }),
  ].filter(Boolean),

  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  css: {
    preprocessorOptions: {
      scss: {
        // No additionalData needed here since we're importing directly in the SCSS files
      },
    },
    postcss: {
      plugins: [
        autoprefixer({
          overrideBrowserslist: [
            '>1%',
            'last 4 versions',
            'Firefox ESR',
            'not ie < 9',
          ],
        }),
      ],
    },
  },

  build: {
    minify: 'terser',
    sourcemap: true,
    terserOptions: {
      compress: {
        drop_console: true,
        drop_debugger: true,
        pure_funcs: ['console.log', 'console.debug', 'console.info'],
        passes: 2,
      },
      mangle: { safari10: true },
      format: { comments: false },
    },
    polyfillDynamicImport: true,
    commonjsOptions: {
      include: [/node_modules/],
    },
    rollupOptions: {
      output: {
        chunkFileNames: 'assets/js/[name]-[hash].js',
        entryFileNames: 'assets/js/[name]-[hash].js',
        assetFileNames: ({ name }) => {
          if (/\.(png|jpe?g|svg|gif|webp|avif)$/.test(name ?? ''))
            return 'assets/images/[name]-[hash][extname]';
          if (/\.(woff2?|ttf|eot|otf)$/.test(name ?? ''))
            return 'assets/fonts/[name]-[hash][extname]';
          if (/\.css$/.test(name ?? ''))
            return 'assets/css/[name]-[hash][extname]';
          return 'assets/[ext]/[name]-[hash][extname]';
        },
      },
    },
    cssCodeSplit: true,
    modulePreload: {
      polyfill: true,
      resolveDependencies: (filename, deps) => {
        return deps.sort((a, b) => {
          if (a.endsWith('.css') && !b.endsWith('.css')) return -1;
          if (!a.endsWith('.css') && b.endsWith('.css')) return 1;
          return a.length - b.length;
        });
      },
    },
    chunkSizeWarningLimit: 1000,
    manifest: true,
  },

  server: {
    host: '0.0.0.0',
    port: 5173,
    https: false,
    hmr: true,
  },

  optimizeDeps: {
    include: [
      'react',
      'react-dom',
      'react-router-dom',
      'framer-motion',
      'react-icons',
      'chart.js',
      'react-chartjs-2',
      'axios',
      'js-cookie',
      'react-quill',
      'react-helmet',
      '@react-oauth/google',
    ],
    force: true,
  },

  performance: {
    hints: mode !== 'development' ? 'warning' : false,
  },
}));
