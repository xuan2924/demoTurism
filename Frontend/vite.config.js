import { defineConfig, loadEnv } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'
// https://vitejs.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const backendApiBase = (env.VITE_BACKEND_API_BASE || 'http://localhost:8080').trim().replace(/\/+$/, '')

  return {
    plugins: [
      uni(),
    ],
    server: {
      port: 3002,
    },
    define: {
      __BACKEND_API_BASE__: JSON.stringify(backendApiBase),
    },
  }
})
