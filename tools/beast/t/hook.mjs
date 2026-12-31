// lets tools/dev/pieces.mjs find meshoptimizer in WARTABLE_TOOLS when the game has no node_modules of its own (bash $K piece)
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) { return s === 'meshoptimizer' ? { url: '${new URL('node_modules/meshoptimizer/index.js', 'file:///' + process.env.WARTABLE_TOOLS.replace(/\\/g, '/') + '/')}', shortCircuit: true } : n(s, c); }`));
