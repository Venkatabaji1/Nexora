import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: true,
    proxy: {
      '/api/auth': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
      '/api/users': {
        target: 'http://localhost:5001',
        changeOrigin: true,
      },
      '/api/products': {
        target: 'http://localhost:5002',
        changeOrigin: true,
      },
      '/api/categories': {
        target: 'http://localhost:5002',
        changeOrigin: true,
      },
      '/api/cart': {
        target: 'http://localhost:5003',
        changeOrigin: true,
      },
      '/api/wishlist': {
        target: 'http://localhost:5003',
        changeOrigin: true,
      },
      '/api/orders': {
        target: 'http://localhost:5003',
        changeOrigin: true,
      },
      '/api/ai': {
        target: 'http://localhost:5004',
        changeOrigin: true,
      },
    },
  },
})
