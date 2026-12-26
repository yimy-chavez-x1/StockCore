import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'


export default defineConfig({
  plugins: [react()],
  server: {
    // manda lo de /api a django, asi no hay que configurar cors
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
