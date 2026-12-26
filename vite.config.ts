import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  base: './', // trang có thể nằm trong thư mục con của một tên miền
  plugins: [react()],
  server: { port: 5181, proxy: { '/ws': { target: 'ws://localhost:5180', ws: true }, '/ds-ban': 'http://localhost:5180' } },
  build: { chunkSizeWarningLimit: 900 },
});
