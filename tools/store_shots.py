"""itch store screenshots for the roguelike (English UI), rendered by headless Chrome over the DevTools protocol.

    py -I tools\\store_shots.py <out_dir> [name ...] [--root build\\itch\\web] [--seed kanul7]
        -> <out_dir>\\<name>.png (1280x720)

Like readme_shots.py (tutorial rooms), but each shot opens a fresh page, starts a run with a fixed seed and
stages the scene through the run test hooks (__yk.ext.run._dev.jump / jumpChunk / openMap) and window.__yk.
Serves --root (default: the itch build, so the shots match what players get). 2026-11-27.
"""
import asyncio, base64, functools, http.server, json, os, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.request
import websockets

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128  # stock backlog 5 overflows on Windows (see readme_shots.py)
    daemon_threads = True


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class CDP:
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    async def call(self, method, **params):
        self.n += 1
        i = self.n
        await self.ws.send(json.dumps({'id': i, 'method': method, 'params': params}))
        while True:
            m = json.loads(await self.ws.recv())
            if m.get('id') == i:
                if 'error' in m:
                    raise RuntimeError(f'{method}: {m["error"]}')
                return m.get('result', {})

    async def eval(self, expr):
        r = await self.call('Runtime.evaluate', expression=expr, awaitPromise=True, returnByValue=True)
        if 'exceptionDetails' in r:
            raise RuntimeError(json.dumps(r['exceptionDetails'])[:800])
        return r['result'].get('value')

    async def until(self, expr, tries=300, step=0.2):
        for _ in range(tries):
            await asyncio.sleep(step)
            try:
                if await self.eval(expr):
                    return True
            except Exception:
                pass
        raise RuntimeError('timed out waiting for ' + expr)
W, H = 1280, 720

HELPERS = r"""
window.__ss = {
  R: () => __yk.ext.run._dev,
  K: () => __yk.ext.K,
  foes: k => __yk.ext.K.extFoes.filter(f => f.kind === k),
  title(on) { const t = document.getElementById('roomTitle'); if (t) t.style.opacity = on ? 1 : 0; },
  toast(on) { const t = document.getElementById('toast'); if (t) t.style.opacity = on ? '' : 0; },
  run(sec) { __yk.pause(false); for (let k = 0; k < Math.round(sec / 0.05); k++) { __yk.step(0.05); __yk.S.invuln = 99; } __yk.pause(true); __yk.S.invuln = 0; __yk.render(); },
  behind(f, d) { __yk.tpw(f.x - Math.sin(f.yaw) * d, f.z - Math.cos(f.yaw) * d); __yk.heroYaw(f.yaw); },
};
true
"""

# Each shot runs in a fresh page after __yk.ready(). SEED is replaced with --seed.
SHOTS = {
    # The branching floor map with room types and the enemies named per node.
    'map': """
        __ss.R().jump(1, 'combat', 'SEED'); __yk.pause(true); __ss.title(false);
        __ss.R().openMap(); await new Promise(r => setTimeout(r, 700));
    """,
    # Pick one of three relics (treasure altar).
    'relic': """
        __ss.R().jump(1, 'treasure', 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        __yk.tpw(11, 6.0); __yk.heroYaw(Math.PI); __yk.render(); __yk.interact(); await new Promise(r => setTimeout(r, 700));
    """,
    # Floor 1 gatekeeper: Twin Wardens. Today the elder is a frozen red ghost; stand behind it.
    'twins': """
        __ss.R().jump(1, 'guard', 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        __ss.run(2.2); __yk.era('now');
        const e = __ss.foes('t2-twin').find(f => f.role === 'elder'); __ss.behind(e, 1.6); __yk.cam(15, 55); __ss.run(0.05);
    """,
    # Floor 2 gatekeeper: the Spider Queen with spiderlings today.
    'queen': """
        __ss.R().jump(2, 'guard', 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false); __yk.era('now');
        __ss.run(2.5);
        const q = __ss.foes('t2-queen')[0]; __yk.tpw(q.x - 4.5, q.z + 2.2); __yk.heroYaw(Math.atan2(q.x - __yk.S.p.x, q.z - __yk.S.p.z)); __yk.cam(17, 55); __ss.run(0.05);
    """,
    # The Warden after a shift during its attack: locked in the swing, back open.
    'warden': """
        __ss.R().jump(3, 'boss', 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        for (let k = 0; k < 100 && !(__yk.boss() && __yk.boss() !== 'pending'); k++) await new Promise(r => setTimeout(r, 100));
        __ss.run(0.5); let b = __yk.boss(); __yk.tpw(b.x - 1.2, b.z + 4.2); __yk.heroYaw(Math.PI + 0.3); __yk.cam(17, 55);
        for (let k = 0; k < 60; k++) { __ss.run(0.05); b = __yk.boss(); if (b.wind > 0.35 || b.charge) break; }
    """,
    # A run room in yesterday: the time hound frozen in today shows as a red ghost; seed bed and pit.
    'roots_past': """
        __ss.R().jumpChunk('t3-m-houndroots', 1, 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        __ss.run(0.6); __yk.era('past'); __yk.tpw(23, 11); __yk.heroYaw(-Math.PI / 2); __yk.cam(16, 55); __ss.run(0.05);
    """,
    'mirror': """
        __ss.R().jumpChunk('t3-m-wraithmirror', 2, 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        __ss.run(0.5); __yk.era('now'); __yk.tpw(9, 5); __yk.heroYaw(Math.PI / 2); __yk.cam(15, 55); __ss.run(0.05);
    """,
    'clock': """
        __ss.R().jumpChunk('t3-m-xbowclock', 2, 'SEED'); __yk.pause(true); __ss.title(false); __ss.toast(false);
        __ss.run(0.5); __yk.era('past'); __yk.tpw(25, 7); __yk.heroYaw(Math.PI / 2); __yk.cam(16, 55); __ss.run(0.3);
    """,
}


async def shot(c, base, name, js, out_dir):
    await c.call('Page.navigate', url=base + '?shots=' + name + str(int(time.time() * 1000)))
    await c.until('window.__yk && __yk.ready() && __yk.ext && __yk.ext.run && __yk.ext.run._dev')
    await c.until('__yk.golemModel()', tries=150)
    await c.eval(HELPERS)
    await c.eval('(async () => {' + js + '; return true; })()')
    await asyncio.sleep(0.5)
    await c.eval('__yk.render(); true')
    data = await c.call('Page.captureScreenshot', format='png')
    out = os.path.join(out_dir, name + '.png')
    with open(out, 'wb') as f:
        f.write(base64.b64decode(data['data']))
    print('saved', out, os.path.getsize(out), flush=True)


async def run(out_dir, names, root, seed):
    os.makedirs(out_dir, exist_ok=True)
    port, dbg = free_port(), free_port()
    srv = Server(('127.0.0.1', port), functools.partial(QuietHandler, directory=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix='yk-store-')
    ch = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={dbg}', f'--user-data-dir={prof}', '--lang=en-US',
                           '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio',
                           '--force-device-scale-factor=1', '--use-angle=d3d11', '--enable-gpu', 'about:blank'],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(150):
            try:
                pages = [t for t in json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list')) if t['type'] == 'page']
                if pages:
                    ws_url = pages[0]['webSocketDebuggerUrl']; break
            except Exception:
                pass
            time.sleep(0.2)
        if not ws_url:
            raise RuntimeError('chrome did not start')
        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws)
            await c.call('Page.enable')
            await c.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=1, mobile=False)
            base = f'http://127.0.0.1:{port}/'
            await c.call('Page.navigate', url=base)
            await c.until("document.readyState === 'complete'")
            await c.eval("localStorage.setItem('yk-lang', 'en'); true")
            for name in names:
                try:
                    await shot(c, base, name, SHOTS[name].replace('SEED', seed), out_dir)
                except Exception as e:
                    print('FAIL', name, str(e)[:300], flush=True)
    finally:
        ch.kill(); ch.wait(); srv.shutdown(); srv.server_close()
        shutil.rmtree(prof, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(1)
    def opt(k, d):
        if k in a:
            i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    root = os.path.abspath(opt('--root', os.path.join(GAME, 'build', 'itch', 'web')))
    seed = opt('--seed', 'kanul7')
    out, names = a[0], a[1:] or list(SHOTS)
    asyncio.run(run(out, names, root, seed))


if __name__ == '__main__':
    main()
