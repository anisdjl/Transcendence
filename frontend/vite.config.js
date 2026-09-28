import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: [process.env.DOMAIN_NAME || 'transcendance.fr'],
    watch: {
      usePolling: true,
    },
  },
})
