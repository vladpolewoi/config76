// Frame capture over raw CDP (no puppeteer). Every frame = renderAt(t) in brag.html.
// node capture.mjs stills <outdir> t1 t2 ...
// node capture.mjs video <out.mp4> <fps> <duration> <posterT>
import { spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const WORK = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [mode, out, ...rest] = process.argv.slice(2);

// static server for work/ (file:// would block @font-face)
const types = { '.html': 'text/html', '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.png': 'image/png', '.js': 'text/javascript' };
const srv = http.createServer((req, res) => {
  const p = path.join(WORK, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(WORK) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const PORT = srv.address().port;

const DBG = 9300 + Math.floor(Math.random() * 500);
const prof = path.join(WORK, `chrome-profile-${process.pid}`);
const chrome = spawn('google-chrome-stable', ['--headless=new', `--remote-debugging-port=${DBG}`, `--user-data-dir=${prof}`,
  '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1920,1080', '--no-first-run',
  '--no-default-browser-check', '--disable-extensions', '--force-color-profile=srgb', 'about:blank'], { stdio: 'ignore' });

let wsUrl;
for (let i = 0; i < 100; i++) {
  try { const l = await (await fetch(`http://127.0.0.1:${DBG}/json/list`)).json();
    const pg = l.find(x => x.type === 'page'); if (pg) { wsUrl = pg.webSocketDebuggerUrl; break; } } catch {}
  await new Promise(r => setTimeout(r, 100));
}
const ws = new WebSocket(wsUrl);
await new Promise(r => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const evw = [];
ws.addEventListener('message', e => { const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { const { res, rej } = pend.get(m.id); pend.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
  else if (m.method) { for (const w of evw) if (w.method === m.method) { w.res(m.params); evw.splice(evw.indexOf(w), 1); } } });
const cdp = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pend.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
const once = method => new Promise(res => evw.push({ method, res }));

await cdp('Page.enable'); await cdp('Runtime.enable');
await cdp('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
const loaded = once('Page.loadEventFired');
await cdp('Page.navigate', { url: `http://127.0.0.1:${PORT}/brag.html` });
await loaded;
const ev = async expr => { const r = await cdp('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; };
await ev('window.brReady');
const shot = async t => { await ev(`renderAt(${t}); document.fonts.ready.then(()=>1)`);
  return Buffer.from((await cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false })).data, 'base64'); };

if (mode === 'stills') {
  fs.mkdirSync(out, { recursive: true });
  for (const t of rest) { fs.writeFileSync(path.join(out, `t${(+t).toFixed(2).padStart(5, '0')}.png`), await shot(+t)); }
} else {
  const [fps, dur, posterT] = rest.map(Number);
  const N = Math.round(fps * dur);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(fps), '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < N; f++) {
    const t = f === 0 ? posterT : f / fps;     // frame 0 = poster
    const buf = await shot(t);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 15 === 0) process.stderr.write(`frame ${f}/${N} ${((Date.now() - t0) / 1000).toFixed(1)}s\n`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
ws.close(); chrome.kill('SIGKILL'); srv.close();
process.exit(0);
