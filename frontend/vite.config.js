import { loadEnv } from 'vite'
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// In development the browser talks to Vite (http://localhost:5173) and Vite forwards /api to the backend.
// This keeps everything on one origin, so the refresh cookie (SameSite=Strict) works without CORS tricks.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [react(), tailwindcss()],
    server: {
      port: 5173,
      proxy: { '/api': { target: env.API_PROXY || 'http://127.0.0.1:8124' } },
    },
    test: { environment: 'jsdom', globals: true, setupFiles: './src/test/setup.js', css: false },
  }
})
