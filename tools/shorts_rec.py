"""세로 쇼츠용 플레이 녹화 — promo_rec.py와 같은 방식(화면 없는 크롬, 1/30초씩 흘리며 한 장씩)을 1080×1920 세로 화면으로.

    py -I tools\\shorts_rec.py <저장 폴더> [장면 …]      장면: probe ghosts backstab shock

결과: <저장 폴더>/<장면>/f00000.jpg …, <장면>.wav(효과음, 그림과 같은 시간), <장면>.json
그다음 유튜브 채널\\shorts-factory\\encode.ps1로 mp4를 만든다(-W 1080 -H 1920, 소리 = <장면>.wav).
"""
import asyncio, functools, json, os, subprocess, sys, tempfile, threading, time, urllib.request
import websockets

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from boss_sim import CDP, Quiet, Server, free_port, CHROME, GAME  # noqa: E402
import promo_rec as P  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
W, H, DSF = 720, 1280, 1.5   # CSS 크기 × 1.5 = 1080×1920


async def opened(r, cam=None):
    await r.open(W, H)
    await r.room("__yk.ext.run._dev.jump(1, 'combat', 'promo')")
    if cam: await r.js('__yk.cam(%s); 1' % cam)


async def snap(r, name):
    d = await r.c.call('Page.captureScreenshot', format='jpeg', quality=90)
    d = d.get('result', d)
    import base64
    os.makedirs(os.path.join(r.out, 'probe'), exist_ok=True)
    with open(os.path.join(r.out, 'probe', name + '.jpg'), 'wb') as f: f.write(base64.b64decode(d['data']))


async def probe(r):
    await opened(r)
    info = await r.js("JSON.stringify({st: __yk.state(), guards: __yk.guards(), room: __yk.S.room && __yk.S.room.id, foes: __yk.ext.K.extFoes.map(f => [f.kind, +f.x.toFixed(1), +f.z.toFixed(1)])})")
    print(info, flush=True)
    await r.fr(5); await snap(r, 'a-start')
    await r.press('ShiftLeft'); await r.fr(30); await snap(r, 'b-shifted')
    await r.js('__yk.cam(11); 1'); await r.fr(3); await snap(r, 'c-cam11')
    print(await r.js('JSON.stringify(__yk.state())'), flush=True)


async def rooms(r):
    await r.open(W, H)
    ids = json.loads(await r.js('JSON.stringify(__yk.rooms())'))
    for i, rid in enumerate(ids):
        try:
            g = json.loads(await r.js('JSON.stringify((__yk.room(%d), [__yk.guards().length, __yk.golems().length, __yk.state().x, __yk.state().z]))' % i))
            print(i, rid, g, flush=True)
        except Exception as e: print(i, rid, 'ERR', repr(e)[:120])
    for sd in ('a', 'b', 'c', 'd', 'e', 'f'):
        info = await r.js("(__yk.ext.run._dev.jump(1, 'combat', %r), JSON.stringify([__yk.S.room.id, __yk.guards().length, __yk.ext.K.extFoes.map(f => f.kind)]))" % sd)
        print('jump', sd, info, flush=True)


async def roomprobe(r):
    await r.open(W, H)
    for rid in ('pair', 'backtoback', 'outpost'):
        await r.room("__yk.room(%r)" % rid)
        await r.js("__yk.era('now'); 1"); await r.fr(5)
        info = await r.js("JSON.stringify({st: [__yk.state().x, __yk.state().z, __yk.state().era], g: __yk.guards(), grid: __yk.grid('past')})")
        print(rid, info, flush=True); print('NOW', await r.js("JSON.stringify(__yk.grid('now'))"), flush=True)
        await snap(r, rid + '-now')
        await r.js("__yk.era('past'); 1"); await r.fr(3); await snap(r, rid + '-past')


CAM = '13, 58, 46'
CAM_WIDE = '14, 60, 52'   # 따라가기 장면: 앞서 걷는 경비까지 화면에 들게   # 세로 화면은 옆이 좁아서 멀리·위에서 넓게 (기본 16, 55, 42)


async def gstate(r, k):
    return json.loads(await r.js('JSON.stringify(__yk.guards()[%d])' % k))


async def take1(r):
    """쌍둥이 경비 방(pair) 한 판: 어제(경비가 걷는다) → Shift로 오늘(붉은 유령) → 뒤로 돌아가 Shift+J 등 찌르기 → 앞쪽 경비 원 안에서 Shift(시간 충격)+J."""
    await r.open(W, H)
    await r.room("__yk.room('pair')")
    await r.js("__yk.era('past'); __yk.cam(%s); document.querySelectorAll('#coins,#coin,.coins').forEach(e => e.style.display = 'none'); 1" % CAM)
    await r.fr(20)
    await r.start('take1'); r.mark('past')
    await r.goto(3, 6.2, 0.3, 50)            # 어제: 경비가 순찰하는 동안 숨어서 조금 움직임
    await r.fr(30)
    print('A', await r.state(), await r.js('__yk.state().alarms'), flush=True)
    await r.press('ShiftLeft'); r.mark('to-now'); await r.fr(36)
    g = await gstate(r, 0); print('g0', g, flush=True)
    import math
    yaw = math.radians(g['yawDeg']); bx, bz = g['x'] - math.sin(yaw) * 2.0, g['z'] - math.cos(yaw) * 2.0
    await r.goto(3, bz, 0.3, 60); await r.goto(bx, bz, 0.25, 160)
    r.mark('behind'); await r.fr(8)
    await r.press('ShiftLeft'); r.mark('to-past1'); await r.fr(4)
    await r.press('KeyJ'); r.mark('stab1')
    await r.until('!__yk.guards()[0].alive', 40); r.mark('kill1'); await r.fr(30)
    print('B', await r.state(), await r.js('JSON.stringify([__yk.state().alarms, __yk.state().kills])'), flush=True)
    await r.press('ShiftLeft'); r.mark('to-now2'); await r.fr(12)
    g = await gstate(r, 1); print('g1', g, flush=True)
    yaw = math.radians(g['yawDeg']); fx, fz = g['x'] + math.sin(yaw) * 2.4, g['z'] + math.cos(yaw) * 2.4
    await r.goto(fx, bz, 0.3, 120); await r.goto(fx, fz, 0.25, 160)
    r.mark('front'); await r.fr(10)
    await r.press('ShiftLeft'); r.mark('to-past2'); await r.fr(3)
    await r.press('KeyJ'); r.mark('stab2')
    await r.until('!__yk.guards()[1].alive', 40); r.mark('kill2'); await r.fr(75)
    print('C', await r.state(), await r.js('JSON.stringify([__yk.state().alarms, __yk.state().kills, __yk.state().hearts])'), flush=True)
    await r.stop()


async def take_outpost(r):
    """outpost: 어제(경비 순찰) → Shift로 오늘(붉은 유령) → 오늘 길로 g0 등 뒤 → Shift + J."""
    import math
    await r.open(W, H)
    await r.room("__yk.room('outpost')")
    await r.js("__yk.era('past'); __yk.cam(%s); 1" % CAM)
    await r.fr(15)
    await r.start('outpost'); r.mark('past')
    await r.goto(3, 13.2, 0.3, 40); await r.fr(45)
    await r.press('ShiftLeft'); r.mark('to-now'); await r.fr(40)
    g = await gstate(r, 0); print('g0', g, flush=True)
    yaw = math.radians(g['yawDeg']); bx, bz = g['x'] - math.sin(yaw) * 2.0, g['z'] - math.cos(yaw) * 2.0
    await r.goto(3, bz, 0.3, 90); await r.goto(bx, bz, 0.25, 90)
    r.mark('behind'); await r.fr(10)
    await r.press('ShiftLeft'); r.mark('to-past'); await r.fr(4)
    await r.press('KeyJ'); r.mark('stab')
    await r.until('!__yk.guards()[0].alive', 40); r.mark('kill'); await r.fr(60)
    print('outpost', await r.state(), await r.js('JSON.stringify([__yk.state().alarms, __yk.state().kills, __yk.state().hearts])'), flush=True)
    await r.stop()


async def take_b2b(r, shift_at=3.75, end_at=15.0):
    """backtoback: 오늘에서 g0 앞 푸른 원 안으로 → shift_at초에 Shift(시간 충격) + J → 어제로 g1 등 뒤까지 → J → 출구 쪽으로."""
    import math
    await r.open(W, H)
    await r.room("__yk.room('backtoback')")
    await r.js("__yk.era('now'); __yk.cam(%s); 1" % CAM)
    await r.fr(15)
    await r.start('b2b'); r.mark('now')
    g = await gstate(r, 0); print('g0', g, flush=True)
    yaw = math.radians(g['yawDeg']); fx, fz = g['x'] + math.sin(yaw) * 2.4, g['z'] + math.cos(yaw) * 2.4
    await r.fr(30); await r.goto(fx, fz, 0.2, 90)
    r.mark('front')
    while r.n < int(shift_at * P.FPS): await r.fr()
    await r.press('ShiftLeft'); r.mark('to-past'); await r.fr(2)
    await r.press('KeyJ'); r.mark('stab1')
    await r.until('!__yk.guards()[0].alive', 40); r.mark('kill1'); await r.fr(24)
    g = await gstate(r, 1); print('g1', g, flush=True)
    yaw = math.radians(g['yawDeg']); bx, bz = g['x'] - math.sin(yaw) * 2.2, g['z'] - math.cos(yaw) * 2.2
    await r.goto(bx, bz, 0.25, 120); r.mark('behind2'); await r.fr(4)
    await r.press('KeyJ'); r.mark('stab2')
    await r.until('!__yk.guards()[1].alive', 40); r.mark('kill2'); await r.fr(40)
    await r.goto(20.5, 5, 0.3, 60); r.mark('exitwalk')
    while r.n < int(end_at * P.FPS): await r.fr()
    print('b2b', await r.state(), await r.js('JSON.stringify([__yk.state().alarms, __yk.state().kills, __yk.state().hearts, __yk.state().doorOpen, __yk.state().ended])'), flush=True)
    await r.stop()


def toward(sx, sz, tx, tz, tol=0.3):
    w = set(); dx, dz = tx - sx, tz - sz
    if dx > tol: w.add('KeyD')
    elif dx < -tol: w.add('KeyA')
    if dz > tol: w.add('KeyS')
    elif dz < -tol: w.add('KeyW')
    return w


async def take_ambush(r, shift_at=9.0, stab_at=19.4, end_at=25.0):
    """ambush(첫 암살): 어제에 순찰하는 경비를 3m 뒤에서 몰래 따라감 → shift_at초에 오늘(붉은 유령으로 멈춤)
    → 오늘에서 유령 옆·앞·반대 옆을 돌아 등 뒤로 → stab_at초에 어제로 + J. 시각은 녹화 시작 기준."""
    import math
    await r.open(W, H)
    await r.room("__yk.room('ambush')")
    await r.js("__yk.era('past'); __yk.tpw(22, 7); __yk.cam(%s); 1" % CAM_WIDE)
    await r.fr(3)
    await r.start('ambush'); r.mark('past')
    while r.n < int(shift_at * P.FPS):
        g = await gstate(r, 0); st = await r.state()
        yaw = math.radians(g['yawDeg']); tx, tz = g['x'] - math.sin(yaw) * 2.3, g['z'] - math.cos(yaw) * 2.3
        await r.hold(toward(st[0], st[1], tx, tz, 0.35)); await r.fr()
    await r.hold(set())
    print('follow', await r.state(), await gstate(r, 0), await r.js('__yk.state().alarms'), flush=True)
    await r.press('ShiftLeft'); r.mark('to-now'); await r.fr(18)
    g = await gstate(r, 0); yaw = math.radians(g['yawDeg'])
    fx, fz, sx, sz = math.sin(yaw), math.cos(yaw), math.cos(yaw), -math.sin(yaw)
    # (앞 m, 옆 m, 이 점에서 기다릴 때까지의 시각) — 말에 맞춰: 유령 앞에서 머물다(3번째 줄) 등 뒤로(쇼츠 2장면 첫 줄)
    for a, b, until in [(0.3, 2.3, 0), (2.1, 0.9, 0), (2.1, 0, 14.6), (0.3, -2.3, 16.4), (-2.3, -0.8, 0), (-2.0, 0, stab_at - 0.25)]:
        await r.goto(g['x'] + fx * a + sx * b, g['z'] + fz * a + sz * b, 0.22, 90)
        if a == 2.1 and b == 0: r.mark('front')
        while r.n < int(until * P.FPS): await r.fr()
    r.mark('behind')
    while r.n < int(stab_at * P.FPS): await r.fr()
    await r.press('ShiftLeft'); r.mark('to-past'); await r.fr(4)
    await r.press('KeyJ'); r.mark('stab')
    await r.until('!__yk.guards()[0].alive', 40); r.mark('kill')
    while r.n < int(end_at * P.FPS): await r.fr()
    print('ambush', await r.state(), await r.js('JSON.stringify([__yk.state().alarms, __yk.state().kills, __yk.state().hearts, __yk.state().doorOpen])'), flush=True)
    await r.stop()


SCENES = {'ambush': take_ambush, 'outpost': take_outpost, 'b2b': take_b2b, 'probe': probe, 'rooms': rooms, 'roomprobe': roomprobe, 'take1': take1}


async def main(out, names):
    os.makedirs(out, exist_ok=True)
    port, dbg = free_port(), free_port()
    httpd = Server(('127.0.0.1', port), functools.partial(Quiet, directory=GAME))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    ch = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={dbg}', f'--user-data-dir={tempfile.mkdtemp(prefix="yk-shorts-")}', '--mute-audio', '--no-first-run',
                           '--autoplay-policy=no-user-gesture-required', '--window-size=1080,1920', '--use-angle=d3d11', '--enable-gpu', '--hide-scrollbars', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
            await c.call('Page.addScriptToEvaluateOnNewDocument', source=P.PRELOAD)
            await c.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=DSF, mobile=False)
            for n in names:
                r = P.Rec(c, out); r.url = f'http://127.0.0.1:{port}/'
                t = time.time()
                try: await SCENES[n](r)
                except Exception as e: print('FAIL', n, repr(e)[:400], flush=True)
                print(n, 'took', round(time.time() - t), 's', flush=True)
            pump.cancel()
    finally:
        subprocess.run(['taskkill', '/T', '/F', '/PID', str(ch.pid)], capture_output=True); httpd.shutdown()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1], sys.argv[2:] or ['probe']))
