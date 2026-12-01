"""홍보 영상용 프레임 녹화 — 화면 없는 크롬에서 세상을 1/30초씩 흘리며 1920×1080 그림을 한 장씩 받는다 (영어, 실제 키 입력).

    py -I tools\\promo_rec.py <저장 폴더> [장면 …]      장면: twins hound queen warden ui (안 적으면 모두)

결과: <저장 폴더>/<장면>/f00000.jpg …, <장면>.wav(그 장면의 효과음, 그림과 같은 시간), <장면>.json(표시한 순간들)
소리: AudioContext를 OfflineAudioContext로 바꿔치기하고 currentTime을 게임 시간으로 두었다가, 장면 끝에 한 번에 그린다 → 그림과 소리가 안 어긋난다.
음악은 끄고 찍는다(편집 때 music.js render로 따로 그려 깐다). 빠른 부분은 게임 시간으로 흘리므로 컴퓨터가 느려도 영상은 매끈하다.
"""
import asyncio, base64, functools, http.server, json, math, os, shutil, subprocess, sys, tempfile, threading, time, urllib.request
import websockets

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from boss_sim import CDP, Quiet, Server, free_port, CHROME, GAME  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
FPS = 30
KEYS = {'ShiftLeft': ('Shift', 16), 'Space': (' ', 32), 'Enter': ('Enter', 13), 'Escape': ('Escape', 27), 'ArrowRight': ('ArrowRight', 39), 'ArrowLeft': ('ArrowLeft', 37)}

PRELOAD = r"""
(() => {
  window.__simT = 0;
  class FakeAC extends OfflineAudioContext {
    constructor() { super(2, 48000 * 40, 48000); window.__fac = this; Object.defineProperty(this, 'currentTime', { get: () => window.__simT }); Object.defineProperty(this, 'state', { get: () => 'running' }); }
    resume() { return Promise.resolve(); } suspend() { return Promise.resolve(); } close() { return Promise.resolve(); }
  }
  window.AudioContext = FakeAC; window.webkitAudioContext = FakeAC;
  try { localStorage.setItem('yk-lang', 'en'); localStorage.setItem('yk-music', 'off'); } catch (e) {}
  window.__adv = dt => { window.__simT += dt; __yk.step(dt, dt / 2); };
  // 그 장면의 효과음을 그려 16비트 WAV(base64)로
  window.__audio = async (t0, t1) => {
    const c = window.__fac; if (!c) return null;
    const b = await OfflineAudioContext.prototype.startRendering.call(c), sr = 48000, a = Math.floor(t0 * sr), n = Math.floor((t1 - t0) * sr);
    const L = b.getChannelData(0), R = b.getChannelData(1), dv = new DataView(new ArrayBuffer(44 + n * 4)), str = (p, s) => { for (let k = 0; k < s.length; k++) dv.setUint8(p + k, s.charCodeAt(k)); };
    str(0, 'RIFF'); dv.setUint32(4, 36 + n * 4, true); str(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 2, true);
    dv.setUint32(24, sr, true); dv.setUint32(28, sr * 4, true); dv.setUint16(32, 4, true); dv.setUint16(34, 16, true); str(36, 'data'); dv.setUint32(40, n * 4, true);
    for (let k = 0; k < n; k++) { dv.setInt16(44 + k * 4, Math.max(-1, Math.min(1, L[a + k] || 0)) * 32767, true); dv.setInt16(46 + k * 4, Math.max(-1, Math.min(1, R[a + k] || 0)) * 32767, true); }
    const u8 = new Uint8Array(dv.buffer); let bin = ''; for (let k = 0; k < u8.length; k += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(k, k + 0x8000));
    return btoa(bin);
  };
})();
"""


def keyinfo(code):
    if code in KEYS: return KEYS[code]
    if code.startswith('Key'): return code[3:].lower(), ord(code[3:])
    if code.startswith('Digit'): return code[5:], ord(code[5:])
    return code, 0


class Rec:
    def __init__(self, c, out):
        self.c, self.out, self.held, self.n, self.rec, self.marks = c, out, set(), 0, False, {}

    async def js(self, code):
        return await self.c.eval(code)

    async def raw(self, code, down):
        k, vk = keyinfo(code)
        p = {'type': 'keyDown' if down else 'keyUp', 'code': code, 'key': k, 'windowsVirtualKeyCode': vk, 'nativeVirtualKeyCode': vk}
        if down and len(k) == 1: p['text'] = k
        await self.c.call('Input.dispatchKeyEvent', **p)

    async def press(self, code):
        await self.raw(code, True); await self.raw(code, False)

    async def hold(self, want):
        for c in self.held - want: await self.raw(c, False)
        for c in want - self.held: await self.raw(c, True)
        self.held = set(want)

    async def fr(self, n=1):
        for _ in range(n):
            await self.js('__adv(%r)' % (1 / FPS))
            if self.rec:
                d = await self.c.call('Page.captureScreenshot', format='jpeg', quality=93)
                d = d.get('result', d)
                with open(os.path.join(self.dir, 'f%05d.jpg' % self.n), 'wb') as f: f.write(base64.b64decode(d['data']))
                self.n += 1

    async def state(self):
        return json.loads(await self.js('JSON.stringify([__yk.S.p.x, __yk.S.p.z, __yk.S.era, __yk.S.hearts, !!__yk.S.down, !!__yk.S.trans])'))

    async def goto(self, x, z, tol=0.28, mx=240):
        for _ in range(mx):
            s = await self.state()
            dx, dz = x - s[0], z - s[1]
            if abs(dx) < tol and abs(dz) < tol or s[4] or s[5]: break
            w = set()
            if dx > tol * .5: w.add('KeyD')
            elif dx < -tol * .5: w.add('KeyA')
            if dz > tol * .5: w.add('KeyS')
            elif dz < -tol * .5: w.add('KeyW')
            await self.hold(w); await self.fr()
        await self.hold(set())

    async def until(self, cond, mx=240):
        for _ in range(mx):
            if await self.js('!!(%s)' % cond): return True
            await self.fr()
        return False

    def mark(self, name):
        self.marks[name] = round(self.n / FPS, 3)

    async def start(self, name):
        self.name, self.dir, self.n, self.marks = name, os.path.join(self.out, name), 0, {}
        shutil.rmtree(self.dir, ignore_errors=True); os.makedirs(self.dir)
        await self.js('__yk.S.hearts=5; __yk.ext.K.drawHearts(); 1')
        self.t0 = await self.js('window.__simT'); self.rec = True

    async def stop(self, audio=True):
        self.rec = False; await self.hold(set())
        t1 = await self.js('window.__simT')
        if audio:
            w = await self.js('window.__audio(%r, %r)' % (self.t0, t1))
            if w:
                with open(os.path.join(self.out, self.name + '.wav'), 'wb') as f: f.write(base64.b64decode(w))
        with open(os.path.join(self.out, self.name + '.json'), 'w', encoding='utf-8') as f: json.dump({'frames': self.n, 'marks': self.marks}, f)
        print(self.name, self.n, 'frames', round(self.n / FPS, 2), 's', self.marks, flush=True)

    async def open(self, w=1280, h=720):
        await self.js('1')
        await self.c.call('Page.navigate', url=self.url)
        for _ in range(300):
            await asyncio.sleep(0.2)
            try:
                if await self.js('!!(window.__yk && __yk.ready())'): break
            except Exception: pass
        await asyncio.sleep(1.5)
        await self.js("(() => { const s = document.createElement('style'); s.textContent = '#help,#hint,#roomTitle,#toast,#prompt{display:none!important}'; document.head.appendChild(s); return 1; })()")
        await self.c.call('Input.dispatchMouseEvent', type='mousePressed', x=w // 2, y=30, button='left', clickCount=1)
        await self.c.call('Input.dispatchMouseEvent', type='mouseReleased', x=w // 2, y=30, button='left', clickCount=1)
        await self.js("__yk.pause(true); __yk.ext.run._dev.jump(1, 'combat', 'promo'); 1")
        for _ in range(60):  # 경비·골렘 모델이 뒤에서 다 받힐 때까지
            if await self.js("!!(__yk.ext.K.CHAR.guard && __yk.ext.K.CHAR.golem)"): break
            await asyncio.sleep(0.3)

    async def room(self, code):
        await self.js(code + '; 1'); await self.js("document.getElementById('toast').style.opacity = 0; 1")
        await self.fr(3)


# ───────── 장면 ─────────
async def twins(r):
    await r.open(); await r.room("__yk.ext.run._dev.jump(1, 'guard', '213171')")
    await r.js("window.TW=k=>__yk.ext.K.extFoes.find(f=>f.kind==='t2-twin'&&f.role===k); window.BH=(f,m)=>[f.x-Math.sin(f.yaw)*m,f.z-Math.cos(f.yaw)*m]; __yk.tpw(23.6,3.2); __yk.cam(13.5); 1")
    await r.fr(45)
    await r.start('twins')
    await r.fr(6)
    await r.goto(28.6, 3.6, 0.5); await r.goto(28.5, 6.8, 0.2)
    await r.fr(6)
    await r.press('ShiftLeft'); r.mark('shift1'); await r.fr(3)
    await r.press('KeyJ'); r.mark('stab1'); await r.fr(14)
    await r.goto(30.2, 12.0, 0.6)
    for _ in range(3):
        b = json.loads(await r.js('JSON.stringify(BH(TW("younger"), 1.35))')); await r.goto(b[0], b[1], 0.2, 60)
    await r.fr(4)
    await r.press('ShiftLeft'); r.mark('shift2'); await r.fr(2)
    await r.press('KeyJ'); r.mark('stab2'); await r.fr(30)
    print('twins hp', await r.js('TW("elder").bossHp + "/" + TW("younger").bossHp'), await r.state())
    await r.stop()


async def hound(r):
    await r.open(); await r.room("__yk.ext.run._dev.jumpChunk('t3-m-houndroots', 1, 'promo')")
    await r.js("window.H=()=>__yk.ext.K.extFoes.find(f=>f.kind==='t2-hound'); 1")
    # 씨앗 심기는 안 찍는다
    await r.goto(5, 13, 0.4); await r.goto(9, 8, 0.35); await r.goto(9.6, 7, 0.2)
    await r.press('ShiftLeft'); await r.fr(12); await r.press('KeyE'); await r.fr(4); await r.press('ShiftLeft'); await r.fr(4)
    await r.goto(10.4, 9, 0.25); await r.js("__yk.cam(13); document.getElementById('prompt').style.visibility='hidden'; 1")
    # 사냥개를 건너편으로 되돌려 놓고 3초 쉰다(흔들림을 알아채지 않게)
    await r.js("H().x=27; H().z=9; H().yaw=-1.57; 1")
    for _ in range(100):
        await r.js("H().x=27; H().z=9; 1"); await r.fr()
    await r.until("H().x < 22.5", 60)
    await r.start('hound')
    await r.until("H().era==='now' && H().x < 15.2", 150); r.mark('shift')
    await r.press('ShiftLeft'); await r.until("!H().alive || H().fall", 60); r.mark('fall'); await r.fr(40)
    print('hound alive', await r.js('H() && H().alive'), await r.state())
    await r.stop()


async def queen(r):
    await r.open(); await r.room("__yk.ext.run._dev.jump(2, 'guard', '213171')")
    await r.js(r"""(() => { const K = __yk.ext.K; for (const f of K.extFoes) if (f.kind === 't2-egg') K.killFoe(f, 'back');
      for (const f of [...K.extFoes]) if (f.kind === 't2-rat') { f.alive = false; f.mk.visible = false; }
      window.Q = () => K.extFoes.find(f => f.kind === 't2-queen'); __yk.tpw(17, 13); __yk.cam(15); return 1; })()""")
    await r.fr(80)
    async def wait_pounce():
        for _ in range(400):
            a = json.loads(await r.js("JSON.stringify((() => { const q = Q(), a = q.act, S = __yk.S; return [a ? a.k : '', a ? a.ph : '', a ? a.t : 0, Math.hypot(S.p.x - q.x, S.p.z - q.z)]; })())"))
            if a[0] == 'pounce' and a[1] == 'wind' and a[2] > 0.5: return True
            if a[0] in ('bite', 'swipe', 'web') and a[1] == 'wind':
                t = json.loads(await r.js("JSON.stringify((() => { const S=__yk.S,q=Q(); const d=Math.hypot(S.p.x-q.x,S.p.z-q.z)||1; return [S.p.x-(S.p.z-q.z)/d*2.4, S.p.z+(S.p.x-q.x)/d*2.4]; })())"))
                await r.goto(t[0], t[1], 0.4, 20)
            elif a[3] < 3.4 or a[3] > 7.6:
                t = json.loads(await r.js("JSON.stringify((() => { const S=__yk.S,q=Q(); const d=Math.hypot(S.p.x-q.x,S.p.z-q.z)||1; return [q.x+(S.p.x-q.x)/d*5.5, q.z+(S.p.z-q.z)/d*5.5]; })())"))
                await r.goto(max(4, min(34, t[0])), max(4, min(22, t[1])), 0.5, 12)
            else: await r.fr()
        return False
    async def dodge_stab(tag):
        t = json.loads(await r.js(r"""JSON.stringify((() => { const S = __yk.S, q = Q(), P = [S.p.x, S.p.z]; let fx = P[0] - q.x, fz = P[1] - q.z; const L = Math.hypot(fx, fz) || 1; fx /= L; fz /= L;
          const mk = s => [P[0] + s * -fz * 1.85 - fx * 1.3, P[1] + s * fx * 1.85 - fz * 1.3], a = mk(1), b = mk(-1); return Math.hypot(a[0] - 19, a[1] - 13) < Math.hypot(b[0] - 19, b[1] - 13) ? a : b; })())"""))
        r.mark('dodge' + tag); await r.goto(t[0], t[1], 0.3, 30)
        await r.until("!Q().act || Q().act.ph === 'rec'", 60); r.mark('land' + tag)
        for _ in range(12):
            t = json.loads(await r.js("JSON.stringify((() => { const S=__yk.S,q=Q(); const d=Math.hypot(S.p.x-q.x,S.p.z-q.z)||1; return [q.x+(S.p.x-q.x)/d*1.7, q.z+(S.p.z-q.z)/d*1.7, d]; })())"))
            if t[2] < 2.3: break
            await r.goto(t[0], t[1], 0.25, 2)
        await r.press('KeyJ'); r.mark('stab' + tag); await r.fr(26)
        print('queen hp', await r.js('Q().bossHp'), await r.state(), flush=True)
    if not await wait_pounce(): print('no pounce')
    await r.js('1')
    await r.start('queen')
    await dodge_stab('1')
    await wait_pounce(); r.mark('wind2')
    await dodge_stab('2')
    await wait_pounce(); r.mark('wind3')
    await dodge_stab('3'); await r.fr(20)
    await r.stop()


async def warden(r):
    await r.open(); await r.room("__yk.ext.run._dev.jump(3, 'boss', 'promo')")
    await r.js("__yk.S.hearts=5; __yk.ext.run.setSand(16); __yk.tpw(17,17); __yk.cam(14.5); 1")
    await r.goto(17, 15.4, 0.25)
    await r.until("__yk.boss().state!=='dormant'", 60)
    await r.fr(20)
    await r.start('warden')
    for k in (1, 2, 3):
        await r.until("__yk.boss().era==='now' && __yk.boss().wind>0 && __yk.boss().z>12.15 && __yk.boss().z<13.85 && __yk.boss().x>14.2 && __yk.boss().x<19.8", 420)
        r.mark('wind%d' % k); await r.fr(8)
        await r.press('ShiftLeft'); r.mark('shift%d' % k)
        await r.until("__yk.boss().fall || !__yk.boss().alive", 90); r.mark('fall%d' % k)
        await r.fr(10)
        if k < 3:
            await r.press('ShiftLeft'); await r.fr(4)
            # 2페이즈 천장은 원 밖으로
            for _ in range(330):
                b = json.loads(await r.js("JSON.stringify([__yk.boss().era, __yk.boss().wind, __yk.boss().kind, __yk.boss().z, __yk.boss().rocks.length, __yk.boss().fall])"))
                if b[0] == 'now' and b[1] > 0 and 12.15 < b[3] < 13.85: break
                if b[2] == 'quake' or b[4]: await r.goto(13.2, 18.4, 0.4, 3)
                else: await r.goto(17, 15.3, 0.25, 3)
                await r.fr()
        else: await r.fr(60)
        print('warden', k, await r.js('JSON.stringify([__yk.boss().hp,__yk.boss().alive])'), await r.state(), flush=True)
    await r.stop()


async def ui(r):
    """지도·유물 고르기 화면 (그림 몇 장)"""
    await r.open()
    d = os.path.join(r.out, 'ui'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    async def snap(n):
        x = await r.c.call('Page.captureScreenshot', format='jpeg', quality=94); x = x.get('result', x)
        with open(os.path.join(d, n + '.jpg'), 'wb') as f: f.write(base64.b64decode(x['data']))
    await r.js("__yk.ext.run._dev.jump(3,'combat','213171'); __yk.ext.run._dev.openMap(); 1"); await asyncio.sleep(1.0); await snap('map')
    await r.press('ArrowRight'); await asyncio.sleep(0.4); await snap('map2')
    await r.open(); await r.js("__yk.ext.run._dev.jump(3,'treasure','213171'); 1"); await r.fr(20)
    await r.goto(9, 7, 0.4); await r.goto(10.9, 6.2, 0.3); await r.fr(5); await r.press('KeyE'); await asyncio.sleep(0.8); await snap('pick')
    # 끝 카드 배경: 같은 방의 오늘과 어제
    await r.open(); await r.js("__yk.ext.run._dev.jump(3,'boss','promo'); 1"); await r.js("__yk.tpw(17,16.6); __yk.cam(15); document.getElementById('hud').style.display='none'; document.getElementById('ext').style.display='none'; 1"); await r.fr(40); await snap('now')
    await r.js("__yk.era('past'); 1"); await r.fr(10); await snap('past')
    print('ui ok', flush=True)


MUSIC_JS = r"""(async m => {
  const X0 = __music.X, En = X0.constructor, Pl = __music.P.constructor, sr = 48000, c = new OfflineAudioContext(2, Math.ceil(sr * m.sec), sr);
  const X = new En(c, c.destination), P = new Pl(X); P.song = m.song; P.era = m.era; P.open(m.era, 0, true); P.next = 0.02;
  P.lv.danger = m.danger || 0; P.lv.phase = m.phase || 0;
  let now = 0; X.t = () => now; const sh = [...m.shifts];
  while (P.next < m.sec - 0.05) { if (sh.length && P.next >= sh[0]) { now = sh.shift(); P.setEra(P.era === 'past' ? 'now' : 'past'); } now = P.next; P.pump(P.next + 0.12); }
  const b = await c.startRendering(), L = b.getChannelData(0), R = b.getChannelData(1), n = L.length, dv = new DataView(new ArrayBuffer(44 + n * 4));
  const str = (p, s) => { for (let k = 0; k < s.length; k++) dv.setUint8(p + k, s.charCodeAt(k)); };
  str(0, 'RIFF'); dv.setUint32(4, 36 + n * 4, true); str(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 2, true);
  dv.setUint32(24, sr, true); dv.setUint32(28, sr * 4, true); dv.setUint16(32, 4, true); dv.setUint16(34, 16, true); str(36, 'data'); dv.setUint32(40, n * 4, true);
  for (let k = 0; k < n; k++) { dv.setInt16(44 + k * 4, Math.max(-1, Math.min(1, L[k])) * 32767, true); dv.setInt16(46 + k * 4, Math.max(-1, Math.min(1, R[k])) * 32767, true); }
  const u8 = new Uint8Array(dv.buffer); let bin = ''; for (let k = 0; k < u8.length; k += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(k, k + 0x8000));
  return btoa(bin);
})(%s)"""


async def music(r):
    """<저장 폴더>/music.json의 조각들을 그린다: [{out, song, era, sec, shifts: [초…], danger, phase}] (promo_edit.py가 쓴다)"""
    await r.open()
    for m in json.load(open(os.path.join(r.out, 'music.json'), encoding='utf-8')):
        w = await r.js(MUSIC_JS % json.dumps(m))
        with open(os.path.join(r.out, m['out']), 'wb') as f: f.write(base64.b64decode(w))
        print('music', m['out'], m['sec'], flush=True)


SCENES = {'twins': twins, 'hound': hound, 'queen': queen, 'warden': warden, 'ui': ui, 'music': music}


async def main(out, names):
    os.makedirs(out, exist_ok=True)
    port, dbg = free_port(), free_port()
    httpd = Server(('127.0.0.1', port), functools.partial(Quiet, directory=GAME))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    ch = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={dbg}', f'--user-data-dir={tempfile.mkdtemp(prefix="yk-promo-")}', '--mute-audio', '--no-first-run',
                           '--autoplay-policy=no-user-gesture-required', '--window-size=1920,1080', '--use-angle=d3d11', '--enable-gpu', '--hide-scrollbars', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(150):
            try:
                pages = [t for t in json.load(urllib.request.urlopen(f'http://127.0.0.1:{dbg}/json/list')) if t['type'] == 'page']
                if pages: ws_url = pages[0]['webSocketDebuggerUrl']; break
            except Exception: pass
            time.sleep(0.2)
        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws); pump = asyncio.ensure_future(c.pump())
            await c.call('Runtime.enable'); await c.call('Page.enable')
            await c.call('Page.addScriptToEvaluateOnNewDocument', source=PRELOAD)
            await c.call('Emulation.setDeviceMetricsOverride', width=1280, height=720, deviceScaleFactor=1.5, mobile=False)
            for n in names:
                r = Rec(c, out); r.url = f'http://127.0.0.1:{port}/'
                t = time.time()
                try: await SCENES[n](r)
                except Exception as e: print('FAIL', n, repr(e)[:400], flush=True)
                print(n, 'took', round(time.time() - t), 's', flush=True)
            pump.cancel()
    finally:
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(ch.pid)], capture_output=True); httpd.shutdown()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1], sys.argv[2:] or ['twins', 'hound', 'queen', 'warden', 'ui']))
