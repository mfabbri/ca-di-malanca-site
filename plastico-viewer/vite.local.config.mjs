import { defineConfig, mergeConfig } from 'vite';
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import base from './vite.config.mjs';

const privateRoot = process.env.CDM_PLASTICO_PRIVATE_ROOT;
if (!privateRoot) {
    throw new Error('Set CDM_PLASTICO_PRIVATE_ROOT to the private asset workspace before starting local development or preview.');
}
const viewerRoot = path.dirname(fileURLToPath(import.meta.url));
const sources = {
    model: path.join(privateRoot, 'export/webhd_v08'),
    basis: path.join(privateRoot, 'viewer/public/basis'),
    census: path.join(privateRoot, 'viewer/public/census'),
    catalog: path.join(privateRoot, 'deployment/v09c_review/src/catalogSeed.ts'),
    historicalMaps: path.join(privateRoot, 'cartografia/originali'),
    dmSans: path.resolve(viewerRoot, '..', 'wp-content/themes/ca-di-malanca-child/assets/fonts/dm-sans-latin.woff2'),
};
const modelFiles = new Set([
    'CaDiMalanca_Plastico_v08_WebHD_etc1s_final.glb',
    'apriltags_reference.json',
    'model_metadata.json',
]);
const basisFiles = new Set(['basis_transcoder.js', 'basis_transcoder.wasm']);
const censusFiles = new Set(['map.webp', 'legend.webp', '2.webp', '3.webp', '3-6.webp', '4.webp', '4-8.webp', '5-10.webp', '7.webp', '11.webp', '12.webp']);
const historicalMapFiles = new Set([
    'M01-carta-territoriale.jpeg', 'M02-riepilogo-manoscritto.jpeg', 'M03-riepilogo-dettaglio.jpeg',
    'M04-valle-purocielo.jpeg', 'M05-carta-12-localita.jpeg', 'M06-carta-topografica-annotata.jpeg',
    'M07-purocielo-zona-operazioni.pdf',
]);
const mime = { '.glb': 'model/gltf-binary', '.json': 'application/json; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpeg': 'image/jpeg', '.pdf': 'application/pdf', '.woff2': 'font/woff2' };

function localAssets() {
    function serve(req, res, next) {
        if (!['GET', 'HEAD'].includes(req.method ?? '')) return next();
        let url;
        try { url = new URL(req.url ?? '/', 'http://127.0.0.1'); } catch { return next(); }
        const basePath = '/plastico/';
        if (!url.pathname.startsWith(basePath)) return next();
        const relative = url.pathname.slice(basePath.length);
        let file;
        if (relative === 'content/catalog.local.json') {
            if (!existsSync(sources.catalog)) return next();
            const source = readFileSync(sources.catalog, 'utf8');
            const start = source.indexOf('{');
            const end = source.lastIndexOf('};');
            if (start < 0 || end <= start) {
                res.statusCode = 500;
                res.end('Private catalog format is invalid');
                return;
            }
            const body = Buffer.from(source.slice(start, end + 1));
            res.statusCode = 200;
            res.setHeader('Content-Type', mime['.json']);
            res.setHeader('Content-Length', body.length);
            res.setHeader('Cache-Control', 'no-store');
            if (req.method === 'HEAD') res.end(); else res.end(body);
            return;
        }
        if (relative === 'wp-content/themes/ca-di-malanca-child/assets/fonts/dm-sans-latin.woff2') {
            file = sources.dmSans;
        } else {
            const parts = relative.split('/');
            if (parts.some(part => !part || part === '.' || part === '..')) return next();
            if (parts.length === 2 && parts[0] === 'cartografia' && historicalMapFiles.has(parts[1])) {
                file = path.join(sources.historicalMaps, parts[1]);
            }
            if (parts.length !== 2) return next();
            const [kind, name] = parts;
            if (kind === 'models' && modelFiles.has(name)) file = path.join(sources.model, name);
            if (kind === 'basis' && basisFiles.has(name)) file = path.join(sources.basis, name);
            if (kind === 'census' && censusFiles.has(name)) file = path.join(sources.census, name);
        }
        if (!file || !existsSync(file) || !statSync(file).isFile()) return next();
        const size = statSync(file).size;
        res.statusCode = 200;
        res.setHeader('Content-Type', mime[path.extname(file)] ?? 'application/octet-stream');
        res.setHeader('Content-Length', size);
        res.setHeader('Cache-Control', 'no-store');
        if (req.method === 'HEAD') return res.end();
        createReadStream(file).on('error', () => { if (!res.headersSent) res.statusCode = 500; res.end(); }).pipe(res);
    }
    return {
        name: 'cdm-private-plastico-assets',
        configureServer(server) { server.middlewares.use(serve); },
        configurePreviewServer(server) { server.middlewares.use(serve); },
    };
}

export default defineConfig(mergeConfig(base, {
    plugins: [localAssets()],
    server: { host: '127.0.0.1', port: 5173, strictPort: true },
    preview: { host: '127.0.0.1', port: 4173, strictPort: true },
}));
