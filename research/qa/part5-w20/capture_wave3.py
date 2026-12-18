import base64, json, pathlib, sys, time
from playwright.sync_api import sync_playwright

INIT_SCRIPT = """
(() => {
  const orig = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    if (type === 'webgl' || type === 'webgl2') {
      attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
    }
    return orig.call(this, type, attrs);
  };
})();
"""

CAMS = json.loads(pathlib.Path('/dev/shm/w20/research/qa/part5-w20/cameras.json').read_text())
TOD = sys.argv[1] # day or night
TARGETS = sys.argv[2].split(',')
OUT = pathlib.Path('/dev/shm/w20_after')
OUT.mkdir(parents=True, exist_ok=True)
cam_map = {c['id']: c for c in CAMS}
t_val = '11.5' if TOD == 'day' else '21.0'

with sync_playwright() as pw:
    for i, cid in enumerate(TARGETS, 1):
        out_file = OUT / f'{cid}_{TOD}.png'
        c = cam_map[cid]
        t0 = time.time()
        browser = pw.chromium.launch(headless=True, args=['--no-sandbox','--enable-webgl','--disable-background-timer-throttling','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage'])
        ctx = browser.new_context(viewport={'width': 640, 'height': 360})
        ctx.add_init_script(INIT_SCRIPT)
        page = ctx.new_page()
        url = f"http://127.0.0.1:3020/?pos={c['x']},{c['z']}&alt={c['alt']}&heading={c['heading']}&pitch={c['pitch']}&t={t_val}&tier=low&rd=160&auto=1&pr=1"
        page.goto(url, wait_until='domcontentloaded', timeout=90000)
        page.wait_for_timeout(15000)
        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        data_url = page.evaluate("() => { const c = document.querySelector('canvas'); return c ? c.toDataURL('image/png') : null; }")
        if data_url and data_url.startswith("data:image/png;base64,"):
            out_file.write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
            print(f"[{i}/{len(TARGETS)}] OK {out_file.name} ({out_file.stat().st_size//1024}KB, {time.time()-t0:.1f}s)", flush=True)
        browser.close()
