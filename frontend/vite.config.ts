import path from 'path';
import product from './product.json';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import { VitePWA } from 'vite-plugin-pwa';

// VITE_SUPABASE_ANON_KEY is intentionally NOT required here: a missing key
// disables the savings leaderboard at runtime (see src/lib/supabase.ts) rather
// than failing the build, so the package/app stays publishable without it.
// ultron gui sets the proxy target without exposing an absolute API URL to the
// browser, so requests stay on Vite's origin even on a custom frontend port.
const apiTarget = process.env.OPENJARVIS_VITE_PROXY_TARGET
  || process.env.VITE_API_URL
  || 'http://localhost:8000';
const omniTarget = (process.env.OMNIROUTE_URL || 'http://127.0.0.1:20128')
  .replace(/\/v1\/?$/, '')
  .replace(/\/+$/, '');
const omniKey = (process.env.OMNIROUTE_API_KEY || '').trim();

export default defineConfig({
  define: {
    'import.meta.env.VITE_ULTRON_CLOUD_MODEL': JSON.stringify(
      process.env.ULTRON_CLOUD_MODEL || process.env.OMNIROUTE_MODEL || 'ultron-free',
    ),
  },
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, './src'),
    },
  },
  plugins: [
    { name: 'product-brand', transformIndexHtml: (html) => html.replaceAll('__PRODUCT_NAME__', product.name.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')) },
    react(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      manifest: {
        name: product.name,
        short_name: product.name,
        description: 'On-device AI assistant',
        theme_color: '#161618',
        background_color: '#161618',
        display: 'standalone',
        icons: [
          { src: 'pwa-192x192.png', sizes: '192x192', type: 'image/png' },
          { src: 'pwa-512x512.png', sizes: '512x512', type: 'image/png' },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
        navigateFallbackDenylist: [/^\/v1\//, /^\/health/, /^\/dashboard/, /^\/api\//],
      },
    }),
  ],
  build: {
    outDir: '../src/ultron/server/static',
    emptyOutDir: true,
    // Preserve the Vite 6 browser baseline for existing desktop webviews.
    target: ['es2020', 'edge88', 'firefox78', 'chrome87', 'safari14'],
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'react', test: /node_modules[\\/](react|react-dom)[\\/]/ },
            {
              name: 'markdown',
              test: /node_modules[\\/](react-markdown|rehype-highlight|remark-gfm)[\\/]/,
            },
            { name: 'charts', test: /node_modules[\\/]recharts[\\/]/ },
            { name: 'router', test: /node_modules[\\/]react-router[\\/]/ },
          ],
        },
      },
    },
  },
  optimizeDeps: { entries: ['index.html'] },
  server: {
    port: 5173,
    headers: {
      'Content-Security-Policy': "connect-src 'self'; media-src 'self' blob:; img-src 'self' data: blob:",
    },
    proxy: {
      // ws: true is required for the /v1/agents/events WebSocket. Without it
      // Vite proxies the HTTP request but not the upgrade, so the socket never
      // opens — no error, no close event, just silence — and every live agent
      // view sits empty in dev while working in a production build.
      '/v1': {
        target: apiTarget,
        changeOrigin: true,
        ws: true,
      },
      '/health': apiTarget,
      '/api': apiTarget,
      // Voice mode talks to the local OmniRoute gateway directly: ~0.3s to
      // first token vs ~4.6s through the agent server's tool-laden prompt.
      ...(process.env.VITE_LOCAL_VOICE !== '1' ? { '/omni': {
        target: omniTarget,
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/omni/, ''),
        ...(omniKey ? { headers: { Authorization: `Bearer ${omniKey}` } } : {}),
      } } : {}),
    },
  },
});
