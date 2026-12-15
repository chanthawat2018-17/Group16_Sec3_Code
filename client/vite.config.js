import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    host: '0.0.0.0',  // ให้คนอื่นใน LAN เข้าถึงได้
    port: 4173,
    proxy: {
      '/ws': {
        // ใช้ IP ของเครื่อง server จริง (ที่รัน backend)
        target: 'ws://192.168.31.195:8000',
        ws: true,
        changeOrigin: true,
      },
    },
  },
})


