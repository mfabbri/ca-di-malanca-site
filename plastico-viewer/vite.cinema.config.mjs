import { defineConfig, mergeConfig } from 'vite';
import localConfig from './vite.local.config.mjs';
export default mergeConfig(localConfig, defineConfig({ cacheDir: './.vite-cache', optimizeDeps: { noDiscovery: true, include: [] } }));
