// usage: node render.js config.json out.mp4            -> full graphics render
//        node render.js config.json stills 1.0 5.5 ...  -> JPEG stills at those times
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [cfgPath, out, ...times] = process.argv.slice(2);
  const CFG = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.addInitScript(c => { window.CFG = c; }, CFG);
  await p.goto('file://' + path.resolve(__dirname, 'howfar.html'));
  await p.evaluate(() => window.init());
  const total = CFG.scenes.reduce((a, s) => a + s.dur, 0), fps = 30, n = Math.round(total * fps);
  if (out === 'stills') {
    for (const t of times) { const d = await p.evaluate(t => window.frame(t), +t);
      fs.writeFileSync(path.join(path.dirname(cfgPath), `still_${t}.jpg`), Buffer.from(d.split(',')[1], 'base64')); }
  } else {
    const tmp = out.replace(/\.mp4$/, '.tmp.mp4');
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(fps), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) { const d = await p.evaluate(t => window.frame(t), i / fps);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); const code = await new Promise(r => ff.on('close', r));
    if (code === 0) fs.renameSync(tmp, out); else { console.error('ffmpeg failed', code); process.exit(1); }
    console.log('frames', n, 'seconds', total);
  }
  await b.close();
})();
