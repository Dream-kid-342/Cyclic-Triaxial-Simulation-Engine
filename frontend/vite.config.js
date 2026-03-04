import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
    plugins: [react()],
    server: {
        port: 5173,
        proxy: {
            '/api': 'http://127.0.0.1:5000',
            '/plots': 'http://127.0.0.1:5000',
            '/run': 'http://127.0.0.1:5000',
            '/report': 'http://127.0.0.1:5000',
            '/csv': 'http://127.0.0.1:5000',
            '/walkthrough': 'http://127.0.0.1:5000'
        }
    }
})
