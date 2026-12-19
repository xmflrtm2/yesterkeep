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


# ───────── 함정 방: 출시 점검 풀이(src/dev/clear-all.js)를 그대로 녹화 ─────────
# 1) 화면 없이 풀이를 한 번 돌리며 입력(키 이벤트·방 불러오기)을 1/60초 틱 번호와 함께 적는다.
# 2) 페이지를 새로 열어 같은 입력을 틱마다 다시 넣으며 2틱(1/30초)마다 찍는다.
# 함정 방의 게임 논리에는 난수가 없어서(난수는 불꽃·먼지 같은 그림뿐) 두 번 돌려도 같은 판이 나온다.
SOLVE_JS = r"""(async (id, cam, lead) => {
  const Y = window.__yk;
  const C = (await import('/src/dev/clear-all.js?' + Date.now())).default; await C.ready();
  const log = []; let tick = 0;
  const step0 = Y.step, room0 = Y.room, de = window.dispatchEvent;
  Y.step = function (sec = 0.1, dt = 1 / 60) { const n = Math.max(1, Math.round(sec / dt)); if (Math.abs(dt - 1 / 60) > 1e-9) log.push([tick, 'dt', dt]);
    for (let k = 0; k < n; k++) { step0.call(Y, dt, dt); tick++; } return Y.state(); };
  Y.room = function (n) { log.push([tick, 'room', n]); const r = room0.call(Y, n); if (cam) Y.cam(...cam); if (lead) Y.step(lead); return r; };
  window.dispatchEvent = function (e) { if (e instanceof KeyboardEvent) log.push([tick, e.type, e.code, e.key]); return de.call(window, e); };
  let res, tries = 0;
  try { for (; tries < 8; tries++) { log.length = 0; tick = 0; res = C.one(id); if (res.cleared && !res.hurts) break; } }
  finally { Y.step = step0; Y.room = room0; window.dispatchEvent = de; }
  return JSON.stringify({ res, log, ticks: tick, tries: tries + 1 });
})(%s, %s, %s)"""

REPLAY_JS = r"""((L, cam) => {
  window.__rp = { log: L, i: 0, tick: 0, dt: 1 / 60, cam };
  window.__rpStep = n => {
    const R = window.__rp, Y = window.__yk;
    for (let k = 0; k < n; k++) {
      while (R.i < R.log.length && R.log[R.i][0] <= R.tick) {
        const e = R.log[R.i++];
        if (e[1] === 'room') { Y.room(e[2]); Y.S.hearts = 5; if (R.cam) Y.cam(...R.cam); }
        else if (e[1] === 'dt') R.dt = e[2];
        else dispatchEvent(new KeyboardEvent(e[1], { code: e[2], key: e[3], bubbles: true }));
      }
      window.__simT += R.dt; Y.step(R.dt, R.dt); R.tick++;
    }
    return R.tick;
  };
  return 1;
})(%s, %s)"""


async def open_plain(r):
    """방 하나만 여는 화면(로그라이크 판으로 들어가지 않음)"""
    await r.js('1')
    await r.c.call('Page.navigate', url=r.url)
    for _ in range(300):
        await asyncio.sleep(0.2)
        try:
            if await r.js('!!(window.__yk && __yk.ready())'): break
        except Exception: pass
    await asyncio.sleep(1.5)
    await r.js("(() => { const s = document.createElement('style'); s.textContent = '#help,#hint,#roomTitle,#toast,#prompt{display:none!important}'; document.head.appendChild(s); return 1; })()")
    await r.c.call('Input.dispatchMouseEvent', type='mousePressed', x=W // 2, y=30, button='left', clickCount=1)
    await r.c.call('Input.dispatchMouseEvent', type='mouseReleased', x=W // 2, y=30, button='left', clickCount=1)
    # 시작 메뉴: '튜토리얼 하기'(또는 처음이면 '튜토리얼부터')를 눌러 닫는다. 안 닫으면 풀이의 WASD가 메뉴를 움직인다
    await r.js("(() => { const b = document.querySelector('[data-k=tut], [data-k=tutHere]'); if (b) b.click(); return !!b; })()")
    await asyncio.sleep(1.0)
    await r.js('__yk.pause(true); 1')
    print('menu left', await r.js("[...document.querySelectorAll('.t1-btn')].filter(b => b.offsetParent).length"), flush=True)
    for _ in range(90):
        if await r.js("!!(__yk.ext.K.CHAR.guard && __yk.ext.K.CHAR.golem && __yk.golemModel())"): break
        await asyncio.sleep(0.3)


async def solvetest(r):
    for cam in (None, [13, 58, 46]):
        await open_plain(r)
        res = await r.js("""(async cam => { const C = (await import('/src/dev/clear-all.js?' + Date.now())).default; await C.ready();
          const Y = __yk, room0 = Y.room; if (cam) Y.room = function (n) { const x = room0.call(Y, n); Y.cam(...cam); return x; };
          for (const id of ['arrows', 'blades']) { Y.room(id); Y.step(0.2); await new Promise(r => setTimeout(r, 800)); Y.step(0.2); }
          const out = ['arrows', 'arrows'].map(id => { const o = C.one(id); const s = Y.state(); return [o.room, o.cleared, o.hurts, o.note, o.kills, s.cell, s.era, s.x, s.z, !!s.trans, !!s.ended, s.doorOpen, Y.golems().length, s.guardsLeft]; }); Y.room = room0; return JSON.stringify(out); })(%s)""" % json.dumps(cam))
        print('cam', cam, res, flush=True)


async def solved(r, room, name, cam=(13, 58, 46), tail=1.0, lead=0):
    """room을 의도한 풀이대로 깨는 장면. 틱 번호 표시(marks)는 shift/stab 시각."""
    await open_plain(r)
    out = json.loads(await r.js(SOLVE_JS % (json.dumps(room), json.dumps(list(cam)), json.dumps(lead))))
    print(name, 'solve', out['res'], 'ticks', out['ticks'], 'events', len(out['log']), 'tries', out.get('tries'), flush=True)
    await open_plain(r)
    await r.js(REPLAY_JS % (json.dumps(out['log']), json.dumps(list(cam))))
    await r.js('__rpStep(1); 1')   # 방 불러오기
    await r.start(name)
    log, li = out['log'], 0
    total = out['ticks'] + int(tail * 60)
    tick = 1
    while tick < total:
        while li < len(log) and log[li][0] <= tick:
            e = log[li]; li += 1
            if e[1] == 'keydown' and e[2] in ('ShiftLeft', 'KeyJ'): r.mark('%s@%d' % (e[2], len(r.marks)))
        tick = await r.js('__rpStep(2)')
        d = await r.c.call('Page.captureScreenshot', format='jpeg', quality=93)
        d = d.get('result', d)
        import base64
        with open(os.path.join(r.dir, 'f%05d.jpg' % r.n), 'wb') as f: f.write(base64.b64decode(d['data']))
        r.n += 1
    print(name, 'state', await r.js('JSON.stringify([__yk.state().era, __yk.state().hearts, __yk.state().alarms, __yk.state().kills, !!__yk.state().trans, !!__yk.state().ended])'), flush=True)
    await r.stop()


async def take_blades(r): await solved(r, 'blades', 'blades', cam=(14, 60, 48), lead=3.2)
async def take_arrows(r): await solved(r, 'arrows', 'arrows', cam=(13, 58, 46))
async def take_raft(r): await solved(r, 'raft', 'raft', cam=(15, 60, 50))
async def take_bars(r): await solved(r, 'bars', 'bars', cam=(14, 60, 48))


async def take_warden(r):
    """성채지기 세 번 떨어뜨리기 (promo_rec.warden을 세로로)"""
    await P.warden(r)


async def take_hound(r):
    """시간 사냥개 + 뿌리 다리 (promo_rec.hound를 세로로)"""
    await P.hound(r)


async def toward_keys(s, tx, tz, tol=0.3):
    w = set()
    if tx - s[0] > tol: w.add('KeyD')
    elif tx - s[0] < -tol: w.add('KeyA')
    if tz - s[1] > tol: w.add('KeyS')
    elif tz - s[1] < -tol: w.add('KeyW')
    return w


async def take_masher(r, end_at=14.0):
    """게으른 연타: 성채지기 앞에서 Shift와 J만 마구 누른다 → 이제는 보스가 따라와 때린다(하트가 준다)"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jump(3, 'boss', 'promo')")
    # 금 간 심장(저주: 최대 하트 +2)을 든 판처럼 하트 7개로 → 연타 봇이 버티는 시간이 길어진다
    await r.js("__yk.ext.stats.maxHearts=7; __yk.S.hearts=7; __yk.ext.run.setSand(16); __yk.tpw(17,17); __yk.cam(14.5); 1")
    await r.goto(17, 15.4, 0.25)
    await r.until("__yk.boss().state!=='dormant'", 60)
    await r.fr(20)
    await r.start('masher')
    k = 0
    while r.n < int(end_at * P.FPS):
        if k % 9 == 0: await r.press('ShiftLeft'); r.mark('shift%d' % k)
        if k % 9 == 5: await r.press('KeyJ')
        s = await r.state()
        b = json.loads(await r.js("JSON.stringify((b => b && b.x != null ? [b.x, b.z] : null)(__yk.boss()))"))
        if b is None or s[3] <= 1: r.mark('stop'); break   # 보스가 사라지거나 하트가 1이면 거기서 멈춘다 (죽는 화면은 안 찍는다)
        await r.hold(await toward_keys(s, b[0], b[1] + 2.2, 0.6) if k % 40 < 28 else set())
        await r.fr(); k += 1
    await r.hold(set())
    print('masher', await r.state(), await r.js('JSON.stringify(__yk.boss())'), r.marks, flush=True)
    await r.stop()


async def take_hound2(r, end_at=16.0):
    """사냥개 전체: 어제로 가서 씨앗 심기 → 오늘 뿌리 다리 → 사냥개가 건널 때 어제로 → 다리가 없어 떨어진다"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jumpChunk('t3-m-houndroots', 1, 'promo')")
    await r.js("window.H=()=>__yk.ext.K.extFoes.find(f=>f.kind==='t2-hound'); __yk.cam(%s); 1" % CAM)
    await r.goto(5, 13, 0.4)
    await r.js("H().x=27; H().z=9; H().yaw=-1.57; 1")
    await r.start('hound2')
    hold = "H().x=27; H().z=9; 1"
    async def fr_hold(n):
        for _ in range(n): await r.js(hold); await r.fr()
    async def go_hold(x, z, tol):
        for _ in range(200):
            s = await r.state()
            if abs(x - s[0]) < tol and abs(z - s[1]) < tol: break
            await r.hold(await toward_keys(s, x, z, tol * .5)); await r.js(hold); await r.fr()
        await r.hold(set())
    await go_hold(9, 8, 0.35); await go_hold(9.6, 7, 0.2)
    await r.press('ShiftLeft'); r.mark('shift-plant'); await fr_hold(12)
    await r.press('KeyE'); r.mark('plant'); await fr_hold(10)
    await r.press('ShiftLeft'); r.mark('shift-grow'); await fr_hold(20)
    await go_hold(11.0, 9, 0.2)   # (12는 다리 위라 어제로 가면 떨어진다) 세로 화면은 옆이 좁다: 다리 바로 앞에 서야 건너오는 사냥개가 보인다
    await r.js("__yk.cam(15, 60, 50); document.getElementById('prompt').style.visibility='hidden'; 1")
    await fr_hold(15); r.mark('release')
    await r.until("H().era==='now' && H().x < 14.9", 240); r.mark('shift')
    await r.press('ShiftLeft'); await r.hold({'KeyA'})   # 바로 왼쪽으로 비켜서 따라온 사냥개에 물리지 않게
    await r.until("!H().alive || H().fall", 60); r.mark('fall'); await r.fr(12); await r.hold(set())
    while r.n < int(end_at * P.FPS): await r.fr()
    print('hound2', await r.js('H() && H().alive'), await r.state(), flush=True)
    await r.stop()


async def take_hound3(r, end_at=9.0):
    """사냥개가 칼을 피하고, 시대를 바꾸면 0.7초 뒤 같은 자리로 따라온다 (뿌리 다리를 건너와 앞에 선 사냥개)"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jumpChunk('t3-m-houndroots', 1, 'promo')")
    await r.js("window.H=()=>__yk.ext.K.extFoes.find(f=>f.kind==='t2-hound'); __yk.cam(%s); 1" % CAM)
    await r.goto(5, 13, 0.4)
    await r.js("H().x=27; H().z=9; H().yaw=-1.57; 1")
    hold = "H().x=27; H().z=9; 1"
    async def go_hold(x, z, tol):
        for _ in range(200):
            s = await r.state()
            if abs(x - s[0]) < tol and abs(z - s[1]) < tol: break
            await r.hold(await toward_keys(s, x, z, tol * .5)); await r.js(hold); await r.fr()
        await r.hold(set())
    await go_hold(9, 8, 0.35); await go_hold(9.6, 7, 0.2)
    await r.press('ShiftLeft'); [await (r.js(hold)) for _ in range(1)]; await r.fr(12); await r.press('KeyE'); await r.fr(10); await r.press('ShiftLeft'); await r.fr(20)
    await go_hold(8.0, 10.5, 0.25)
    await r.js("document.getElementById('prompt').style.visibility='hidden'; 1")
    await r.until("H().x < 22.5 || true", 1)
    await r.start('hound3')
    await r.until("Math.hypot(H().x - __yk.S.p.x, H().z - __yk.S.p.z) < 3.2", 300); r.mark('near')
    await r.press('KeyJ'); r.mark('stab'); await r.fr(24)
    await r.press('ShiftLeft'); r.mark('shift'); await r.hold({'KeyS'}); await r.fr(10); await r.hold(set())
    await r.until("H().era==='past'", 60); r.mark('follow')
    while r.n < int(end_at * P.FPS): await r.fr()
    print('hound3', await r.js("JSON.stringify([H().alive, H().era, H().x, H().z])"), await r.state(), r.marks, flush=True)
    await r.stop()


async def take_sand2(r, end_at=12.0):
    """모래: 어제로 가서 걷는 동안 모래가 줄고, 다 떨어지면 오늘로 끌려온다(뿌리 다리 방, 사냥개는 치운다)"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jumpChunk('t3-m-houndroots', 1, 'promo')")
    await r.js("for (const f of [...__yk.ext.K.extFoes]) { f.alive = false; if (f.mk) f.mk.visible = false; } __yk.cam(%s); __yk.ext.run.setSand(3.2); 1" % CAM)
    await r.goto(5, 13, 0.4)
    await r.start('sand2')
    await r.fr(12)
    await r.press('ShiftLeft'); r.mark('shift-past'); await r.fr(4)
    pts = [(9, 8), (9.6, 6), (6, 6), (5, 11), (9, 12)]
    k, seen_past = 0, False
    while r.n < int(end_at * P.FPS):
        s = await r.state()
        if s[2] == 'past': seen_past = True
        if s[2] == 'now' and seen_past and 'pulled' not in r.marks: r.mark('pulled')
        tx, tz = pts[k % len(pts)]
        if abs(tx - s[0]) < 0.4 and abs(tz - s[1]) < 0.4: k += 1; continue
        await r.hold(await toward_keys(s, tx, tz, 0.2)); await r.fr()
    await r.stop()


async def take_twins(r): await P.twins(r)
async def take_queen(r): await P.queen(r)


async def take_sand(r, end_at=14.0):
    """모래: 어제에 머무는 동안 위쪽 모래가 줄고, 다 떨어지면 오늘로 끌려온다"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jump(1, 'combat', 'promo')")
    await r.js("for (const f of [...__yk.ext.K.extFoes]) { f.alive = false; if (f.mk) f.mk.visible = false; } __yk.guards().forEach((g, i) => 0); __yk.cam(%s); 1" % CAM)
    await r.js("__yk.ext.run.setSand ? __yk.ext.run.setSand(4.2) : __yk.ext.run.addSand(-99); 1")
    s0 = await r.state(); print('sand start', s0, await r.js("JSON.stringify(__yk.ext.run.R && __yk.ext.run.R())"), flush=True)
    await r.fr(10)
    await r.start('sand')
    await r.fr(20)
    await r.press('ShiftLeft'); r.mark('to-past'); await r.fr(6)
    x, z = s0[0], s0[1]
    pts = [(x + 4, z), (x + 4, z - 4), (x, z - 4), (x, z)]
    k = 0
    while r.n < int(end_at * P.FPS):
        s = await r.state()
        if s[2] == 'now' and 'pulled' not in r.marks: r.mark('pulled')
        if 'pulled' in r.marks: await r.hold(set()); await r.fr(); continue
        tx, tz = pts[k % len(pts)]
        if abs(tx - s[0]) < 0.4 and abs(tz - s[1]) < 0.4: k += 1; continue
        w = set()
        if tx - s[0] > 0.2: w.add('KeyD')
        elif tx - s[0] < -0.2: w.add('KeyA')
        if tz - s[1] > 0.2: w.add('KeyS')
        elif tz - s[1] < -0.2: w.add('KeyW')
        await r.hold(w); await r.fr()
    await r.stop()


async def take_map(r):
    """매번 달라지는 층 지도: 지도 열기 → 갈래 고르기(화살표) 몇 번"""
    await r.open(W, H); await r.room("__yk.ext.run._dev.jump(2, 'combat', '213171')")
    await r.js('__yk.cam(%s); 1' % CAM)
    await r.start('map')
    await r.fr(15)
    await r.js('__yk.ext.run._dev.openMap(); 1'); r.mark('map')
    await r.fr(30)
    for _ in range(4):
        await r.press('ArrowRight'); await r.fr(22)
    await r.press('ArrowLeft'); await r.fr(30)
    await r.stop()


# ───────── 12/20 ep01-s1p (12/14 정지 쇼츠를 플레이 영상으로) ─────────
async def bridgeprobe(r):
    await r.open(W, H)
    for rid in ('bridge', 'bars'):
        await r.room("__yk.room(%r)" % rid)
        print(rid, await r.js("JSON.stringify({st: [__yk.state().x, __yk.state().z, __yk.state().era, __yk.state().cell]})"), flush=True)
        for cam in ('13, 58, 46', '16, 60, 52', '18, 62, 56'):
            for era in ('now', 'past'):
                await r.js("__yk.era(%r); __yk.cam(%s); 1" % (era, cam)); await r.fr(4)
                await snap(r, '%s-%s-%s' % (rid, era, cam.replace(', ', '_')))



async def until_t(r, t):
    while r.n < int(t * P.FPS): await r.fr()


async def take_bridge(r, end_at=24.6):
    """bridge(무너진 다리): 오늘(구덩이) → 5.0초 Shift 어제(다리, 발밑 고리) → 10.4초 오늘 → 14.9초 어제로 다리를 건너
    → 19.3초 다 건넌 뒤 오늘(뒤가 다시 구덩이). 시각은 ep01-s1p 목소리 시간표(장면 1 = 0~14.45, 장면 2 = 14.45~23.65)에 맞춤."""
    await r.open(W, H)
    await r.room("__yk.room('bridge')")
    await r.js("__yk.era('now'); __yk.tpw(9, 7); __yk.cam(18, 62, 56); document.querySelectorAll('#coins,#coin,.coins').forEach(e => e.style.display = 'none'); 1")
    await r.fr(3)
    await r.start('bridge'); r.mark('now')
    await until_t(r, 1.5); await r.goto(12.4, 7, 0.25, 90); r.mark('edge')
    await until_t(r, 5.0); await r.press('ShiftLeft'); r.mark('shift-past1')
    await until_t(r, 10.4); await r.press('ShiftLeft'); r.mark('shift-now1')
    await until_t(r, 14.9); await r.press('ShiftLeft'); r.mark('shift-past2')
    await until_t(r, 15.3); await r.goto(21.0, 7, 0.25, 120); r.mark('crossed')
    print('crossed at', round(r.n / P.FPS, 2), await r.state(), flush=True)
    await until_t(r, 19.3); await r.press('ShiftLeft'); r.mark('shift-now2')
    await until_t(r, end_at)
    print('bridge', await r.state(), await r.js('JSON.stringify([__yk.state().era, __yk.state().hearts, __yk.state().cell, !!__yk.state().ended])'), flush=True)
    await r.stop()


async def take_bars2(r, end_at=16.5):
    """bars(창살 감옥): 어제 창살 앞까지 → 2.4초 Shift 오늘 → 무너진 오른쪽 벽 틈(어제 벽은 유리 윤곽)으로 지나감
    → 출구 앞 → 장면 4(10.06초~) 11.2초에 다시 어제로(창살이 돌아옴). ep01-s1p 장면 3 = 0~9.76, 장면 4 = 9.76~14.76."""
    await r.open(W, H)
    await r.room("__yk.room('bars')")
    await r.js("__yk.era('past'); __yk.cam(16, 60, 52); document.querySelectorAll('#coins,#coin,.coins').forEach(e => e.style.display = 'none'); 1")
    await r.fr(3)
    await r.start('bars2'); r.mark('past')
    await until_t(r, 0.6); await r.goto(13, 13.3, 0.25, 60); r.mark('at-bars')
    await until_t(r, 2.4); await r.press('ShiftLeft'); r.mark('shift-now')
    await until_t(r, 2.9); await r.goto(17, 13, 0.25, 60); await r.goto(17, 7.2, 0.25, 90); r.mark('through')
    print('through at', round(r.n / P.FPS, 2), await r.state(), flush=True)
    await until_t(r, 7.2); await r.goto(13.2, 7, 0.25, 60); r.mark('near-exit')
    await until_t(r, 11.2); await r.press('ShiftLeft'); r.mark('shift-past')   # 끝 장면(해 보세요)은 어둡게 넘어가지 않게 출구로 안 가고 어제로
    await until_t(r, 12.4); await r.goto(13, 7.6, 0.25, 40); r.mark('idle')
    await until_t(r, end_at)
    print('bars2', await r.state(), await r.js('JSON.stringify([__yk.state().era, __yk.state().hearts, __yk.state().cell, !!__yk.state().ended, !!__yk.state().trans])'), flush=True)
    await r.stop()


SCENES = {'ambush': take_ambush, 'outpost': take_outpost, 'b2b': take_b2b, 'probe': probe, 'rooms': rooms, 'roomprobe': roomprobe, 'take1': take1,
          'blades': take_blades, 'arrows': take_arrows, 'raft': take_raft, 'bars': take_bars, 'warden': take_warden, 'hound': take_hound,
          'solvetest': solvetest, 'twins': take_twins, 'queen': take_queen, 'masher': take_masher, 'hound2': take_hound2, 'hound3': take_hound3, 'sand2': take_sand2, 'sand': take_sand, 'map': take_map, 'bridgeprobe': bridgeprobe, 'bridge': take_bridge, 'bars2': take_bars2}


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
