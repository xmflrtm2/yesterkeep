// T1 런 구조·절차 생성 — 슬롯 파일. 이 트랙의 코드는 이 파일과 src/ext/t1/ 아래에만 둔다 (docs/roguelike/BRIEF-common.md)
// 하는 일: 튜토리얼(13방) → 런. 런 = 층 3개(층마다 갈림길 지도 5줄) + 마지막 성채지기. 방은 조각(EXT.chunks + 튜토리얼 방 + T1 일반 조각)을
// 이어 붙여 만들고, 시드(?seed=)로 같은 런을 다시 만든다. 모래 = 어제에 머물 수 있는 시간. 죽으면 요약 → 런 사이 재화(기억) → 다시.
// 방과 방 사이에서 localStorage에 저장하고, 창을 다시 열면 그 방부터 이어 한다. T4에 내주는 손잡이는 EXT.run (docs/roguelike/t1.md).
import { EXT } from '../ext.js';
import './t1/en.js';
import { makeRng, newSeed } from './t1/rng.js';
import { flip, canJoin, join, vary, toRoom, reachCheck, setFlipChars } from './t1/gen.js';
import { library, byId } from './t1/chunks.js';
import { TYPES, ROWS, genFloor, choices, mapHtml } from './t1/map.js';
import { UI, SND } from './t1/ui.js';
import { landingRoom, TEMP, FLOOR_NAME, buildAltar } from './t1/temp-rooms.js';
import { riddleFor } from './t1/riddles.js';
import { themeWeight, addRubble, applyGrade, ambient, themeRoom } from './t1/theme.js';
import { icon } from './t5/icons.js'; // T5: 화면 기호 → 그린 아이콘

const KEY = { run: 'yk-run', tut: 'yk-tut', meta: 'yk-meta' };
// 층마다: 지도 줄(0~4)마다 노리는 조각 단계(tierAt, 소수면 그 비율로 올림), 두 조각을 이어 붙일 확률, 방을 깰 때 받는 모래, 모래 최대
// 2차(11/15): 1차는 층마다 tier 1~2/2~3/3~4를 고르게 뽑아 1층 앞쪽이 쉬웠다(합친 판 직접 플레이: 1층을 하트 0개 잃고 깸, 첫 퍼즐은 곧장 뛰면 끝)
// → 줄마다 단계가 오르고, 1층 첫 두 줄도 tier 2. tier 1·"생각 없는" 조각은 혼자 안 쓰고 다른 조각과 이어 붙일 때만. 깊을수록 모래 최대가 줄어든다
export const FLOORS = [null,
  { tierAt: [2, 2, 2.4, 2, 3], join: 0.4, clear: 2.5, sand: 16 },
  { tierAt: [2.5, 3, 3.2, 3, 4], join: 0.65, clear: 2, sand: 15 },
  { tierAt: [3, 3.5, 4, 4, 4, 4], join: 0.85, clear: 1.5, sand: 14 },
];
// 혼자 두면 곧장 걸어서 끝나는 조각 (조각이 think: 0을 주어도 같음)
const THINK0 = new Set(['tut-bridge', 'tut-bars', 't3-crumble1']);
const mustJoin = (c, floor, row) => c.think === 0 || THINK0.has(c.id) || (floor === 1 && row <= 1 && (c.tier || 1) <= 1);
// 모래(초). 어제에 있으면 1초에 1(×EXT.stats.sandDrain)씩 준다. 오늘에서는 reserve까지만 천천히 차올라 갇히지 않게
// 11/13 직접 플레이(시드 123, 14방): 최대 20·처치 1.5·조각 4로는 방을 나올 때마다 거의 가득 → 모래가 고민거리가 안 됐다(상점에서 쓴 뒤에만 빠듯)
// → 최대 16, 처치 1, 조각 3, 층 보너스 5, 상점 5. 어제에서 기다리기만 하는 풀이(경비가 돌아서길 어제에서 기다림)는 바닥나게
// 2차(11/15 직접 플레이): 오늘에서 차오르는 한도 3초로는 사냥개 꾀기(띠 건너 깨우고 다시 건너오기 ≈ 4초)를 못 해 방이 막혔다 → 5초. 차오르는 빠르기는 그대로(0.3/초, 0→5에 17초)
export const SAND = { max: 16, start: 16, shard: 3, kill: 1.0, elite: 3, floorBonus: 5, reserve: 5, trickle: 0.3, enterMin: 0.35, low: 4,
  // 성채지기 방: 싸움 자체가 시대 전환이라 모래가 바닥나면 이길 길이 없었다(11/13 봇: 모래 0 → 150초 동안 4번만 맞힘, 런 끝)
  // → 이 방에서는 0.6배로 줄고, 성채지기를 맞힐 때마다 모래가 쏟아진다(+4)
  bossDrain: 0.6, bossHit: 4,
  // 문지기 칸(1·2층 끝): 11/16 직접 플레이 — 오늘에서 5초까지만 차오른 채 쌍둥이 앞에 서서 싸움 중 모래가 2초까지 떨어졌다 → 들어설 때(R도) 최소 8초
  guardMin: 8 };
const CHALLENGE = new Set(['combat', 'puzzle', 'elite', 'guard']);
EXT.stats.sandMax = EXT.stats.sandMax ?? SAND.max;   // T4가 늘리거나 줄인다
EXT.stats.sandDrain = EXT.stats.sandDrain ?? 1;      // T4가 바꾼다 (0.8 = 20% 느리게 줄어듦)
// 좌우 뒤집기 때 바꿀 방향 글자 — 다른 트랙이 { 'a': 'b', 'b': 'a' }처럼 더한다(T1 기본: 거울 '/'↔'\')
EXT.flipChars = EXT.flipChars || {}; setFlipChars(EXT.flipChars);
// T4 꼴로 등록된 보물·상점·쉼터의 지도 설명 (2차: T4 방인데 지도엔 T1 임시 방 설명이 떠 맞지 않았다 — T4 문서 11장 기준)
const T4_DESC = {
  treasure: N('제단에서 유물·축복 셋 중 하나 (건너뛰면 금화 +4)'),
  shop: N('금화로 유물·하트·모래를 사요'),
  rest: N('하트 2개 회복 또는 유물 강화 — 모래는 가득'),
};

let K = null;
let st = null;            // 런 상태 (저장되는 것)
const R = { mode: 'tut', rows: null, cur: null, next: null, gotN: 0, killsRewarded: 0, enemies0: 0, part: -1, resumeHearts: null, lowT: 0, sandEl: null, plusT: 0, lastSand: 0, warned: {} };
const ROOMTYPES = {};     // T4: type → fn(ctx) → 방 데이터
const EXTRA_TYPES = {};   // T4가 새로 만든 지도 칸 종류 { rows, weight }

/* ───────── 저장 ───────── */
const ls = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* 이번만 */ } },
  del(k) { try { localStorage.removeItem(k); } catch (e) { /* */ } },
};
const tutDone = () => ls.get(KEY.tut, 0) === 1;
// 런 사이 저장 'yk-meta'는 T4(meta.js)와 같은 열쇠·같은 필드 이름(memory·runs·wins·best·total·unlocked)을 쓴다.
// T4가 있으면 기억 계산·저장은 T4 몫(EXT.t4.endRun), T1은 안 쓴다. 없으면 T1이 같은 필드로 쓰되 모르는 필드(unlocked 등)는 그대로 둔다
const T4 = () => EXT.t4 || null;
const meta = () => { const m = ls.get(KEY.meta, {}) || {}; return Object.assign(m, { memory: m.memory | 0, runs: m.runs | 0, wins: m.wins | 0, best: m.best | 0, total: m.total | 0, bestFloor: m.bestFloor | 0 }); };
function save() {
  if (!st || st.pending) return;
  st.saved = Date.now();
  if (T4() && T4().snapshot) { try { st.t4 = T4().snapshot(); } catch (e) { console.error('[T1] t4 snapshot', e); } }
  ls.set(KEY.run, st);
}
function loadSaved() { const s = ls.get(KEY.run, null); return s && s.v === 1 && s.seed && s.floor >= 1 && s.floor <= 3 ? s : null; }
// 런 방의 별 기록(yk-best)은 남기지 않는다 — main.js가 출구에서 저장한 것을 바로 지움 (튜토리얼 기록만 남게)
function cleanBest(id) { if (!id || !/^run-/.test(id)) return; const b = ls.get('yk-best', {}); if (b[id]) { delete b[id]; ls.set('yk-best', b); } }

/* ───────── 런 만들기 ───────── */
function freshState(seed) {
  return { v: 1, seed: String(seed), floor: 1, pos: { row: -1, col: 0 }, visited: [], phase: 'landing', hearts: K ? K.STAT.maxHearts : 5, sand: SAND.start,
    recipe: null, used: [], mem: 0, stats: { rooms: 0, kills: 0, time: 0, hurts: 0, sandUsed: 0, shifts: 0, deepest: 1 }, t4: {}, started: Date.now() };
}
// 층별 최대(16·15·14) + T4가 sandMax를 바꿨으면 그 차이만큼, × sandMul(T4 유물 모래주머니)
const sandMax = () => Math.max(1, ((st && FLOORS[st.floor] ? FLOORS[st.floor].sand : SAND.max) + ((EXT.stats.sandMax || SAND.max) - SAND.max)) * (EXT.stats.sandMul ?? 1));
function withMeta(room, m) { room.t1 = m; return room; }
function landing(floor, opts) { return withMeta(landingRoom(floor, opts), { kind: 'landing', floor }); }
function enterRun(seed, pending = false) {
  st = freshState(seed); st.pending = pending;
  R.mode = 'run'; R.rows = genFloor(st.seed, 1, EXTRA_TYPES); R.cur = null; R.next = null; R.warned = {};
  if (K) { for (const id of [...K.S.got]) if (id.startsWith('run-')) K.S.got.delete(id); }
  if (!pending) beginRun();
  return landing(1);
}
// 런이 정말 시작될 때(메뉴에서 고른 뒤 포함): 저장 + T4 런 시작(유물·금화 초기화, 해금 적용)
function beginRun() {
  st.pending = false;
  if (T4() && T4().startRun) { try { T4().startRun(); } catch (e) { console.error('[T1] t4 startRun', e); } }
  save(); EXT.emit('runStart', st);
}
function enterResume(s) {
  st = s; st.pending = false;
  if (T4() && T4().restore && s.t4) { try { T4().restore(s.t4); } catch (e) { console.error('[T1] t4 restore', e); } }
  R.mode = 'run'; R.rows = genFloor(st.seed, st.floor, EXTRA_TYPES); R.cur = null; R.next = null; R.warned = {};
  R.resumeHearts = st.hearts;
  EXT.emit('runResume', st);
  if (st.phase === 'room' && st.pos.row >= 0) {
    const node = R.rows[st.pos.row] && R.rows[st.pos.row][st.pos.col];
    if (node) { try { return buildNodeRoom(node, true); } catch (e) { console.error('[T1] resume build', e); } }
  }
  return landing(st.floor, { label: N('이어하기'), hint: st.phase === 'map' || st.pos.row >= 0 ? N('출구로 가면 지도가 열려요 — 고르던 곳부터') : undefined });
}

/* ───────── 방 만들기 ───────── */
// 2차: 비대칭 — 노린 단계보다 하나 어려운 건 0.4, 하나 쉬운 건 0.15 (쉬운 조각이 수가 많아 평균이 끌려 내려갔다: 3층 첫 줄 평균 2.45)
const tierW = (ct, want) => ({ 0: 1, 1: 0.4, 2: 0.08, '-1': 0.15, '-2': 0.02 })[(ct || 1) - want] || 0;
const GATE_TAGS = ['gatekeeper', 'boss'];
function pickPool(lib, wantTags, tier, used, prefer, floor) {
  const pool = lib.filter(c => !c.hasBoss && !c.tags.includes('link') && !c.tags.some(t => GATE_TAGS.includes(t)) && c.tags.some(t => wantTags.includes(t)));
  // 2층부터 전투 칸은 적이 많은 조각을 조금 더 (적 하나당 +12%×(층-1)) — 3층 방의 적 수가 2층과 같았다
  const nFoes = c => (c.guards || []).length + (c.golems || []).length + (c.foes || []).length;
  const crowd = c => (prefer === 'combat' || prefer === 'elite') && floor >= 2 ? 1 + 0.12 * (floor - 1) * nFoes(c) : 1;
  return { pool, w: c => (c.weight || 1) * tierW(c.tier, tier) * (used.includes(c.id) ? 0.12 : 1) * (prefer && c.tags.includes(prefer) ? 3 : 1) * themeWeight(c, floor) * crowd(c) };
}
// 지도 줄 → 노리는 tier (소수 부분은 그 확률로 한 단계 위)
function tierFor(floor, row, rng) { const t = (FLOORS[floor].tierAt[row] ?? FLOORS[floor].tierAt[FLOORS[floor].tierAt.length - 1]); return Math.min(4, Math.floor(t) + (rng.chance(t - Math.floor(t)) ? 1 : 0)); }
function genRecipe(type, rng, floor, row = 0) {
  const F = FLOORS[floor], lib = library(EXT);
  let tier = tierFor(floor, row, rng);
  const strong = type === 'elite' || type === 'guard';
  if (type === 'elite') tier = Math.min(4, tier + 1);
  // 문지기 자리: T2 미니 보스 조각(tags에 'gatekeeper'나 'boss', floor가 이 층이면 우선) → 혼자 쓴다(join:true면 이어 붙임)
  if (type === 'guard') {
    const gk = lib.filter(c => !c.hasBoss && c.tags.some(t => GATE_TAGS.includes(t)) && (c.floor == null || c.floor === floor));
    if (gk.length) {
      const A = rng.weighted(gk, c => (c.floor === floor ? 4 : 1) * (tierW(c.tier, tier) || 0.05) * (st.used.includes(c.id) ? 0.2 : 1));
      return { a: A.id, fa: A.flip !== false && rng.chance(0.5), b: null, fb: false, dir: null, tier, type, gate: true };
    }
  }
  const wantA = type === 'puzzle' ? ['puzzle'] : ['combat', 'elite'];
  let { pool, w } = pickPool(lib, wantA, tier, st.used, strong ? 'elite' : type === 'puzzle' ? 'puzzle' : 'combat', floor);
  // 정예·문지기 칸은 꼭 싸워야 하는 적이 있는 조각만 — 12/1 통판 플레이에서 3층 문지기가 '석궁 아래의 태엽'(적은 선택 1명뿐인 퍼즐)으로 나와 싸움 없이 성채지기 앞까지 갔다.
  // 문지기는 퍼즐 조각을 빼고 적 둘 이상 (재 보니 3층 문지기 150판 중 17판이 적 0~1명이었다)
  if (strong) { const p2 = pool.filter(c => needFoes(c) >= (type === 'guard' ? 2 : 1) && !(type === 'guard' && c.tags.includes('puzzle'))); if (p2.length) pool = p2; }
  if (!pool.length) return null;
  // 혼자 두면 생각할 거리가 없는 조각은 이어 붙일 수 있을 때만 (1층 첫 두 줄의 tier 1 포함)
  const cand = pool.filter(c => !(mustJoin(c, floor, row) && c.join === false));
  const A = rng.weighted(cand.length ? cand : pool, w);
  const fa = A.flip !== false && rng.chance(0.5);
  const rec = { a: A.id, fa, b: null, fb: false, dir: null, tier, type };
  const joinP = type === 'guard' || mustJoin(A, floor, row) ? 1 : F.join + (type === 'elite' ? 0.35 : 0);
  if (A.join !== false && rng.chance(joinP)) {
    const wantB = type === 'puzzle' ? ['puzzle', 'combat'] : ['combat', 'puzzle', 'elite'];
    const pb = pickPool(lib, wantB, tier, [...st.used, A.id], type === 'puzzle' ? 'puzzle' : 'combat', floor);
    const cands = pb.pool.filter(c => c.id !== A.id && c.join !== false);
    const order = [];
    const left = cands.slice();
    while (left.length && order.length < 14) { const c = rng.weighted(left, pb.w); order.push(c); left.splice(left.indexOf(c), 1); }
    // 뒤집은 A가 이어 붙일 수 없으면 안 뒤집은 쪽으로도 (11/13: 1층 문지기가 뒤집힌 "좁은 회랑" 하나뿐이라 너무 작았다)
    const fas = A.flip !== false ? [fa, !fa] : [false];
    outer: for (const fa2 of fas) { const a = fa2 ? flip(A) : A; for (const B of order) for (const fb of rng.shuffle(B.flip !== false ? [false, true] : [false])) for (const dir of rng.shuffle(['E', 'N'])) {
      if (canJoin(a, fb ? flip(B) : B, dir)) { rec.fa = fa2; rec.b = B.id; rec.fb = fb; rec.dir = dir; break outer; }
    } }
  }
  // 꼭 이어야 하는 조각인데 짝을 못 찾으면 그 조각을 빼고 다시
  if (!rec.b && mustJoin(A, floor, row) && cand.length > 1) return genRecipe(type, rng, floor, row);
  return rec;
}
function fromRecipe(rec, vrng) {
  const A = byId(EXT, rec.a); if (!A) return null;
  let c = rec.fa ? flip(A) : A, name = $t(A.name || A.id);
  const B = rec.b && byId(EXT, rec.b);
  if (B) { const b = rec.fb ? flip(B) : B; if (canJoin(c, b, rec.dir)) { c = join(c, b, rec.dir); name += ' · ' + $t(B.name || B.id); } }
  return { c: vary(c, vrng, rec.tier), name };
}
function buildNodeRoom(node, resume = false) {
  const f = st.floor;
  const m = { kind: 'node', floor: f, row: node.row, col: node.col, type: node.type };
  const id = `run-${st.seed}-${f}-${node.row}-${node.col}`;
  const nRows = (R.rows && R.rows.length) || ROWS;
  const label = $t('{0}층 · {1}', f, `${node.row + 1}/${nRows}`) + ' · ' + $t(typeMeta(node.type).name);
  const ctx = { floor: f, row: node.row, col: node.col, type: node.type, seed: st.seed, rng: makeRng(st.seed, 'type', f, node.row, node.col), K, state: st, temp: TEMP[node.type] };
  let room = null;
  if (node.type === 'boss') {
    const heart = K.ROOMS.find(r => r.id === 'heart');
    room = { ...heart, id: 'run-heart', label, hint: N('공격하는 순간, 그는 시간을 놓친다'), tip: heart.hint, t1tip2: heart.tip, t1riddle: true };
  } else if (ROOMTYPES[node.type] || TEMP[node.type]) {
    const rt = ROOMTYPES[node.type];
    try { room = rt ? (typeof rt === 'function' ? rt(ctx) : rt.make({ tier: f, label, floor: f, rng: ctx.rng, seed: st.seed })) : TEMP[node.type](ctx); } catch (e) { console.error('[T1] room type', node.type, e); }
    if (!room && TEMP[node.type]) room = TEMP[node.type](ctx);
    if (room && !room.past && room.room) room = room.room;
    if (room && room.start && room.exit && !room.past.some(r => r.includes('@'))) room = toRoom({ ...room, w: room.past[0].length, h: room.past.length, parts: [], shards: room.shards || [] }, {});
    room = { ...room, id, label };
  } else {
    const { rec, built } = planNode(node, resume);
    room = toRoom(built.c, { id, name: built.name, label });
    // 2차: 런에서는 시작 칸이 오늘에도 서 있을 수 있으면 오늘에서 시작 — 어제에서 시작하면 방을 읽는 동안 모래가 줄었다(11/15 직접 플레이: 가라앉은 열쇠·달과 물의 방)
    if (room.startEra === 'past') { const j = room.now.findIndex(r => r.includes('@')), i = j >= 0 ? room.now[j].indexOf('@') : -1; const below = i >= 0 ? (built.c.now[j] || '')[i] : null; if (below && '.,%='.includes(below) || below === '@') room.startEra = 'now'; }
    setHints(room);
    // 적 없는 함정 방(가시·화살·칼날뿐): 함정에 맞으면 방을 처음부터 — 2차: Shift 연타 봇이 '가시 회랑'을 하트 2개 내고 조금씩 전진해 밀고 지나갔다
    room.t1trap = !(room.guards || []).length && !(room.golems || []).length && !(room.foes || []).length && /[\^$AY]/.test(room.past.join(''));
    const tparts = (room.t1parts || []).filter(p => /^(t1|tut)-/.test(p.id));
    addRubble(room, f, makeRng(st.seed, 'rubble', f, node.row, node.col), (i, j) => tparts.some(p => i >= p.x && i < p.x + p.w && j >= p.y && j < p.y + p.h));
    st.recipe = rec;
    if (!resume) { st.used.push(rec.a); if (rec.b) st.used.push(rec.b); }
  }
  return withMeta(room, m);
}
// 지도 칸 → 쓸 조각 조합(rec)과 조각(built). 같은 시드·같은 칸·같은 st.used면 늘 같은 결과이고 부작용이 없다
// → 방 만들기(buildNodeRoom)와 지도 칸 설명(previewNode: 그 방에 실제로 나올 적)이 같이 쓴다
function planNode(node, resume = false, quiet = false) {
  const f = st.floor;
  let rec = resume && st.recipe && st.recipe.a ? st.recipe : null;
  if (!rec) rec = genRecipe(node.type === 'guard' ? 'guard' : node.type, makeRng(st.seed, 'room', f, node.row, node.col), f, node.row);
  const vr = () => makeRng(st.seed, 'vary', f, node.row, node.col);
  let built = rec && fromRecipe(rec, vr());
  if (built) {
    const chk = reachCheck(toRoom(built.c, { name: built.name }), EXT.chars);
    if (!chk.ok) { // 이어 붙인 게 안 풀리면 첫 조각만
      if (!quiet) console.warn('[T1] generated room failed reach check, using first chunk', rec, chk.why);
      rec = { ...rec, b: null }; built = fromRecipe(rec, vr());
    }
  }
  if (!built) { rec = { a: 't1-sentry', fa: false, b: null, tier: 1, type: node.type }; built = fromRecipe(rec, vr()); }
  return { rec, built };
}
// 지도 칸 설명: 전투·정예·문지기·퍼즐 칸은 그 칸에 실제로 만들어질 방(같은 레시피)을 미리 짜 보고 방 이름과 적을 적는다
// (11/15 개발자님 "전투 방 설명도 적에 맞게": 전에는 전투 칸이 늘 "경비와 골렘을 모두 쓰러뜨려야"라 마법사 방에서도 그렇게 나왔다)
const NAME_GUARD = N('경비'), NAME_GOLEM = N('골렘');
// 배치에 optional이 없어도 스스로 출구를 안 막는 적: 거미 알, required가 아닌 두 시대의 눈 (t2/bosses.js · t2/deep.js)
const SELF_OPT = { 't2-egg': () => true, 't2-watcher': d => !d.required };
// 출구를 막는 적의 수 (조각의 경비·골렘·선택이 아닌 적)
const needFoes = c => (c.guards || []).length + (c.golems || []).length + (c.foes || []).filter(d => !(d.optional || (SELF_OPT[d.kind] && SELF_OPT[d.kind](d)))).length;
const PREV = new Map();
function previewNode(node) {
  if (!st || !['combat', 'elite', 'puzzle', 'guard'].includes(node.type) || ROOMTYPES[node.type] || TEMP[node.type]) return null;
  const key = [st.seed, st.floor, node.row, node.col, st.used.join(',')].join('|');
  if (PREV.has(key)) return PREV.get(key);
  let out = null;
  try {
    const { built } = planNode(node, false, true);
    const c = built.c, need = new Map(), opt = new Map(), pairs = new Set();
    let n = 0, o = 0;
    const add = (m, k) => m.set(k, (m.get(k) || 0) + 1);
    for (const g of c.guards || []) { add(need, NAME_GUARD); n++; }
    for (const g of c.golems || []) { add(need, NAME_GOLEM); n++; }
    for (const d of c.foes || []) {
      const isOpt = !!(d.optional || (SELF_OPT[d.kind] && SELF_OPT[d.kind](d)));
      if (isOpt) o++; else n++;
      if (d.pair) { if (pairs.has(d.kind + d.pair)) continue; pairs.add(d.kind + d.pair); } // 쌍둥이 간수: 한 쌍을 이름 하나로
      const F = EXT.foes[d.kind];
      add(isOpt ? opt : need, (F && F.name) || d.kind);
    }
    out = { name: built.name, need, opt, n, o };
  } catch (e) { console.error('[T1] map preview', e); }
  if (PREV.size > 200) PREV.clear();
  PREV.set(key, out);
  return out;
}
function nodeInfo(n) {
  const tm = typeMeta(n.type), p = previewNode(n);
  const list = m => [...m].map(([k, v]) => $t(k) + (v > 1 ? ' ×' + v : '')).join(' · ');
  const head = `<b style="color:${tm.color}">${icon(n.type, { fb: tm.icon })} ${$t(tm.name)}</b>${p ? ` <span class="t1-rname">— ${p.name}</span>` : ''}`;
  let body = $t(tm.desc);
  // 규칙 문장은 통째로 줄을 넘긴다(inline-block) — 적 목록이 길면 "… 더 / 줘요"처럼 끝 두 글자만 넘어갔다 (11/15 3층 정예 칸)
  const rule = k => `<span class="t1-rule">${$t(k)}</span>`;
  if (p) {
    const need = list(p.need), opt = p.opt.size ? `<span class="t1-opt">${$t('{0}(선택)', list(p.opt))}</span>` : '';
    const foes = [need, opt].filter(Boolean).join(' · ');
    if (n.type === 'guard') {
      const g = list(new Map([...p.need].filter(([k]) => $t(k) !== p.name))), gf = [g, opt].filter(Boolean).join(' · ');
      // 3층 문지기는 이기면 지도 없이 곧장 성채지기에게 (11/15 3층 직접 플레이: "이기면 아래층으로"가 떠 있었다)
      const toBoss = R.rows && R.rows.some(r => r.some(x => x.type === 'boss'));
      body = (gf ? gf + ' — ' : '') + rule(toBoss ? N('층의 끝. 이기면 곧장 성채지기에게') : tm.desc);
    }
    else if (n.type === 'elite') body = need ? `${foes} — ${rule('정예 접두어가 붙고, 모래와 기억을 더 줘요')}` : $t(tm.desc);
    else if (n.type === 'combat') body = need ? `${foes} — ${rule('모두 쓰러뜨려야 출구가 열려요')}` : `${opt ? opt + ' — ' : ''}${rule('꼭 쓰러뜨릴 적은 없어요. 출구까지 가면 돼요')}`;
    else if (need) body = `${$t('장치와 적')}: ${foes} — ${rule('모두 쓰러뜨려야 출구가 열려요')}`; // 퍼즐 조각 + 전투 조각
  }
  return `${head}<br>${body}`;
}
// 안내 3단계: 수수께끼 → (두 번 실패) 조각의 원래 안내 → (네 번 실패) tip. 이어 붙인 방은 조각마다(지금 있는 조각 기준)
function setHints(room) {
  for (const p of room.t1parts || []) {
    const c = byId(EXT, p.id) || { id: p.id, tags: [] };
    p.riddle = riddleFor(c); p.hint0 = p.hint; p.tip0 = p.tip;
  }
  const p0 = (room.t1parts || [])[0];
  if (!p0) return room;
  room.hint = p0.riddle; room.tip = p0.hint0 || p0.tip0; room.t1tip2 = p0.hint0 ? p0.tip0 : null; room.t1riddle = true;
  return room;
}
export function typeMeta(type) { return TYPES[type] || { icon: '?', name: type, desc: '', color: '#ccc' }; }

/* ───────── 모래 ───────── */
function addSand(n, why) {
  if (!st) return 0;
  const before = st.sand;
  st.sand = Math.max(0, Math.min(sandMax(), st.sand + n));
  const got = st.sand - before;
  if (got > 0.05 && R.sandEl) { const p = R.sandEl.querySelector('.plus'); p.textContent = '+' + (Math.round(got * 10) / 10); p.style.opacity = 1; R.plusT = 1.4; if (K && why !== 'quiet') SND.sand(K); }
  EXT.emit('sand', got, why, st);
  return got;
}
const doShift = () => (K.tryShift ? K.tryShift() : window.__yk ? window.__yk.shift() : 'busy');
function nearestStand(era) {
  const S = K.S, ci = K.cellOf(S.p.x), cj = K.cellOf(S.p.z);
  let best = null, bd = 1e9;
  for (let j = cj - 3; j <= cj + 3; j++) for (let i = ci - 3; i <= ci + 3; i++) {
    if (!K.stand(era, i, j)) continue;
    const x = i * K.T + 1, z = j * K.T + 1, d = Math.hypot(x - S.p.x, z - S.p.z);
    if (d < bd) { bd = d; best = [x, z]; }
  }
  return best;
}
// 모래가 다 떨어지면 오늘로 끌려온다. 그 자리가 오늘 막혀 있으면 가장 가까운 오늘 바닥으로 밀려난 뒤. 오늘 구덩이 위면 떨어진다(main.js가 처리)
function forceToday() {
  const S = K.S;
  if (S.era !== 'past') return;
  let r = doShift();
  if (r === 'blocked') { const p = nearestStand('now'); if (p) { S.p.x = p[0]; S.p.z = p[1]; S.shiftCd = 0; r = doShift(); } }
  if (r === 'ok' || r === 'fall') { K.toast($t('모래가 다 떨어졌어요 — 오늘로 끌려왔어요'), 2.2); SND.empty(K); EXT.emit('sandOut', st); }
}
function drawSand(dt) {
  const el = R.sandEl; if (!el || !st) return;
  const S = K.S, mx = sandMax(), v = st.sand;
  el.querySelector('.bar i').style.width = (100 * v / mx).toFixed(1) + '%';
  el.querySelector('.bar u').style.left = (100 * SAND.reserve / mx).toFixed(1) + '%';
  el.querySelector('.n').textContent = $t('{0}초', v.toFixed(1));
  const node = R.cur && R.cur.t1 && R.cur.t1.kind === 'node';
  el.classList.toggle('drain', node && S.era === 'past');
  el.classList.toggle('low', node && S.era === 'past' && v < SAND.low && v > 0);
  el.classList.toggle('empty', v < SAND.enterMin);
  if (R.plusT > 0) { R.plusT -= dt; if (R.plusT <= 0) el.querySelector('.plus').style.opacity = 0; }
}
function setRunUI(on) { document.body.classList.toggle('t1run', !!on); }

/* ───────── 화면: 시작 메뉴 · 지도 · 요약 ───────── */
function metaLine() { const M = meta(); return M.runs ? $t('기억 {0} · 런 {1}번 · 가장 깊이 {2}층 · 성공 {3}번', M.memory, M.runs, M.bestFloor, M.wins) : $t('기억 {0}', M.memory); }
function showMenu() {
  const saved = st && !st.pending;
  // 튜토리얼 첫 방이 뒤에 깔려 있으면(튜토리얼을 안 깼고 이어할 런도 없음) 처음 온 사람의 메뉴:
  // 튜토리얼부터(추천) / 바로 런 — 11/15 개발자님 "원하는대로 선택 가능하게" (전엔 13방을 다 깨야 런이 열려 심사자가 런을 못 볼 수 있었다)
  const fresh = !saved && R.mode === 'tut';
  const where = saved ? (st.phase === 'room' && st.pos.row >= 0 ? $t('{0}층 · {1}번째 방', st.floor, st.pos.row + 1) : $t('{0}층 입구', st.floor)) : '';
  const html = `<div class="t1-h t1-logo">${icon('era-past')}<span>${$t('어제의 성채')}</span>${icon('era-now')}</div>
    <div class="t1-sub">${$t('매번 달라지는 성채를 세 층 내려가 성채지기를 쓰러뜨리세요.')}<br>${$t('하트는 방을 지나도 그대로, 모래는 어제에 머물 시간이에요.')}</div>
    <div class="t1-btns">
      ${fresh ? `<button class="t1-btn main" data-k="tutHere">${$t('튜토리얼부터')}<small>${$t('처음이라면 추천 · 13개 방에서 규칙을 배우고 성채지기까지')}</small></button>` : ''}
      ${saved ? `<button class="t1-btn main" data-k="cont">${$t('이어하기')}<small>${where} · ${icon('heart')} ${st.hearts} · ${icon('sand')} ${st.sand.toFixed(0)}</small></button>` : ''}
      <button class="t1-btn ${saved || fresh ? '' : 'main'}" data-k="new">${$t(fresh ? '바로 런 시작' : '새 런')}${saved ? `<small>${$t('지금 런은 사라져요')}</small>` : fresh ? `<small>${$t('튜토리얼을 건너뛰고 세 층 내려가기')}</small>` : ''}</button>
      ${fresh ? '' : `<button class="t1-btn" data-k="tut">${$t(tutDone() ? '튜토리얼 다시 하기' : '튜토리얼 하기')}<small>${$t('13개 방 + 성채지기')}</small></button>`}
    </div>
    <div class="t1-meta">${metaLine()}</div>
    <div class="t1-small">${$t('Shift/L 시대 전환 · WASD 이동 · J 찌르기 · Space 구르기 · E 상호작용')}<br>${$t('Shift를 연달아 눌러 윈도우 고정키 창이 뜨면 \'아니요\'를 누르세요. Shift 대신 L로도 시대를 바꿀 수 있어요.')}</div>`;
  let sure = false;
  UI.show(html, (k, el) => {
    if (k === 'cont' || k === 'tutHere') { UI.close(); return; } // tutHere: 뒤에 깔린 튜토리얼 첫 방 그대로
    if (k === 'new') {
      // 이어할 런이 있으면 한 번 더 눌러야 새로 시작 ("클릭해서 시작"을 누른 자리가 바로 이 단추라 실수로 런을 날릴 뻔했다 — 11/13 직접 플레이)
      if (saved && !sure) { sure = true; el.innerHTML = `${$t('새 런')}<small>${$t('한 번 더 누르면 지금 런을 버리고 새로 시작해요')}</small>`; SND.deny(K); return; }
      startRoomNow(enterRun(newSeed())); return;
    }
    if (k === 'tut') { startTutorial(); }
  }, { cls: 'menu' });
}
function startRoomNow(room) {
  UI.close(true);
  const S = K.S;
  S.down = null; K.hud.down.style.opacity = 0; S.trans = null; K.hud.fade.style.opacity = 0; S.falling = 0; S.py = 0; S.ended = false; K.hud.end.style.display = 'none';
  S.hearts = K.STAT.maxHearts;
  if (st) st.hearts = S.hearts;
  K.loadRoom(room);
  K.freeze(false);
}
function startTutorial() {
  UI.close(true);
  R.mode = 'tut'; R.cur = null; setRunUI(false);
  const S = K.S;
  for (const id of [...S.got]) if (id.startsWith('run-')) S.got.delete(id);
  S.down = null; K.hud.down.style.opacity = 0; S.trans = null; K.hud.fade.style.opacity = 0; S.ended = false; K.hud.end.style.display = 'none';
  S.hearts = K.STAT.maxHearts; S.shifts = 0; S.falls = 0; S.blocked = 0; S.time = 0; S.hurts = 0; S.kills = 0; S.runPast = 0; S.runStars = 0; S.runAlarms = 0;
  st = null; // 저장된 런은 그대로 둔다 — 다음에 메뉴에서 이어할 수 있게
  K.loadRoom(0);
  K.freeze(false);
}
function openMap() {
  st.phase = 'map'; st.hearts = K.S.hearts; save();
  const can = choices(R.rows, st.pos);
  EXT.emit('mapOpen', can, st);
  const here = st.pos.row >= 0 ? st.pos : null;
  const html = `<div class="t1-h">${$t(FLOOR_NAME[st.floor])}</div>
    <div class="t1-bar"><span class="h">${icon('heart')}${K.S.hearts} / ${K.STAT.maxHearts}</span><span class="s">${icon('sand')}${$t('{0}초', st.sand.toFixed(1))} / ${sandMax()}</span>${T4() ? '' : `<span class="m">${icon('memory')}${$t('기억')} ${st.mem}</span>`}</div>
    ${mapHtml(R.rows, st.visited, can, here, typeMeta)}
    <div class="t1-info"></div>
    <div class="t1-small">${$t('←/→ 고르기 · Enter 들어가기 · 아래에서 위로, 맨 위가 이 층의 끝')}</div>`;
  const ov = UI.show(html, k => pickNode(k), {
    cls: 'map',
    order: (a, b) => parseFloat(a.style.left) - parseFloat(b.style.left),
    onSel: el => { const [r, c] = el.dataset.k.split(',').map(Number), n = R.rows[r][c]; const box = UI.ov && UI.ov.querySelector('.t1-info'); if (box) box.innerHTML = nodeInfo(n); },
  });
  return ov;
}
function pickNode(k) {
  const [r, c] = k.split(',').map(Number);
  const node = R.rows[r] && R.rows[r][c];
  if (!node) return;
  st.pos = { row: r, col: c };
  R.next = buildNodeRoom(node);
  st.phase = 'room'; save();
  SND.pick(K);
  EXT.emit('roomPick', node, st);
  UI.close();
}
function endRun(result) {
  if (!st) return;
  const won = result === 'win';
  if (won) st.mem += 10;
  ls.del(KEY.run);
  const old = st, seed = st.seed, t4 = T4();
  // 기억(런 사이 재화): T4가 있으면 T4의 계산(지난 방 + 층×3 + 이기면 10 + 금화÷4)과 저장을 쓴다
  let gain = null;
  if (t4 && t4.endRun) { try { gain = t4.endRun({ won, floors: won ? 3 : old.floor - 1, rooms: old.stats.rooms }); } catch (e) { console.error('[T1] t4 endRun', e); gain = null; } }
  const M = meta();
  if (gain == null) { gain = old.mem; M.memory += gain; M.total += gain; M.runs++; if (won) M.wins++; }
  M.bestFloor = Math.max(M.bestFloor, old.floor);
  ls.set(KEY.meta, M);
  EXT.emit('runEnd', result, old);
  (won ? SND.win : SND.dead)(K);
  const t = Math.floor(old.stats.time), mm = Math.floor(t / 60), ss = t % 60;
  const row = (a, b) => `<b>${a}</b><span>${b}</span>`;
  const html = `<div class="t1-h">${result === 'win' ? $t('성채지기를 쓰러뜨렸어요!') : $t('성채에 쓰러졌어요')}</div>
    <div class="t1-sub">${result === 'win' ? $t('세 층을 지나 성채의 심장까지. 성채의 어제가 멈췄어요.') : $t('{0}에서 시간이 멈췄어요.', $t(FLOOR_NAME[old.floor]))}</div>
    <div class="t1-stats">
      ${row($t('내려간 층'), $t('{0}층', old.floor))}${row($t('지난 방'), old.stats.rooms)}${row($t('쓰러뜨린 적'), old.stats.kills)}
      ${row($t('맞은 횟수'), old.stats.hurts)}${row($t('어제에서 쓴 모래'), $t('{0}초', old.stats.sandUsed.toFixed(1)))}${row($t('걸린 시간'), $t('{0}분 {1}초', mm, ss))}
    </div>
    <div class="t1-meta">${icon('memory')} ${$t('기억 +{0}', gain)} → ${$t('모두 {0}', M.memory)}</div>
    <div class="t1-small">${$t('기억은 런이 끝나도 남아요.')} · ${$t('시드 {0}', seed)}</div>
    <div class="t1-slot"></div>
    <div class="t1-btns">
      <button class="t1-btn main" data-k="new">${$t('새 런')}</button>
      <button class="t1-btn" data-k="same">${$t('같은 시드로 다시')}<small>${$t('시드 {0}', seed)}</small></button>
      ${t4 && t4.openMeta ? `<button class="t1-btn" data-k="meta">${$t('기억의 서고')}<small>${$t('기억으로 새 유물·해금')}</small></button>` : ''}
      <button class="t1-btn" data-k="tut">${$t('튜토리얼 다시 하기')}</button>
    </div>`;
  st = null;
  setRunUI(false);
  const ov = UI.show(html, k => {
    if (k === 'tut') return startTutorial();
    if (k === 'meta') { // T4 해금 창 → 닫으면 새 런
      UI.close(true);
      Promise.resolve(t4.openMeta({ gain: 0, cont: $t('새 런') })).catch(e => console.error(e)).then(() => startRoomNow(enterRun(newSeed())));
      return;
    }
    startRoomNow(enterRun(k === 'same' ? seed : newSeed()));
  }, { cls: 'summary' });
  try { EXT.emit('runSummary', ov.querySelector('.t1-slot'), { result, state: old, meta: M, gain }); } catch (e) { console.error(e); }
}

/* ───────── 제단 (임시 상점·쉼터) ───────── */
let altar = null;
const nearAltar = () => altar && altar.left > 0 && Math.hypot(K.S.p.x - altar.x, K.S.p.z - altar.z) < 2.1 && !K.S.trans;
const SHOP_COST = 5;
function useAltar() {
  const S = K.S;
  if (altar.kind === 'shop') {
    if (S.hearts >= K.STAT.maxHearts) { K.toast($t('하트가 가득해요')); SND.deny(K); return true; }
    if (st.sand < SHOP_COST) { K.toast($t('모래가 모자라요 ({0}초 필요)', SHOP_COST)); SND.deny(K); return true; }
    st.sand -= SHOP_COST; S.hearts++; altar.left--; K.drawHearts(); SND.heal(K);
    K.toast($t('하트 +1 (모래 -{0})', SHOP_COST));
  } else {
    const h0 = S.hearts; S.hearts = Math.min(K.STAT.maxHearts, S.hearts + 2); st.sand = sandMax(); altar.left--; K.drawHearts(); SND.heal(K);
    K.toast($t('쉬었어요 — 하트 +{0}, 모래 가득', S.hearts - h0));
    K.FX.motes(altar.x, 0.8, altar.z, { n: 30, color: ['#ffb35a', '#fff0c0'], speed: 2, up: 2.2, life: 1.2, spread: 0.6 });
  }
  if (altar.left <= 0 && altar.orb) altar.orb.material.emissiveIntensity = 0.15;
  st.altar = st.altar || {}; st.altar[R.cur.id] = altar.left; save();
  return true;
}

/* ───────── 훅 ───────── */
EXT.on('init', k => {
  K = k;
  UI.init(K);
  const el = document.createElement('div');
  el.className = 't1-sand';
  el.innerHTML = '<span class="gl">' + icon('sand') + '</span><div class="bar"><i></i><u></u></div><span class="n"></span><span class="plus"></span>';
  document.getElementById('ext').appendChild(el);
  R.sandEl = el;
});
EXT.on('startRoom', () => {
  const q = new URLSearchParams(location.search);
  const seedQ = q.get('seed');
  const saved = loadSaved();
  if (seedQ) {
    if (saved && saved.seed === seedQ && !q.has('fresh')) return enterResume(saved);
    return enterRun(seedQ);
  }
  if (q.has('tutorial')) { R.mode = 'tut'; return undefined; }
  if (saved) { const room = enterResume(saved); showMenu(); return room; }
  if (tutDone()) { const room = enterRun(newSeed(), true); showMenu(); return room; }
  R.mode = 'tut';
  showMenu(); // 처음 온 사람도 고른다: 튜토리얼부터 / 바로 런 (튜토리얼 첫 방은 뒤에 깔림)
  return undefined;
});
EXT.on('roomLoad', room => {
  const m = room.t1;
  altar = null;
  if (!m || R.mode !== 'run' || !st) { setRunUI(false); R.cur = null; return; }
  setRunUI(true);
  const S = K.S;
  const restart = R.cur && R.cur.id === room.id;
  R.cur = room; R.part = -1; R.gotN = S.got.size; R.bossHp = null; R.tip2shown = false; R.tip2 = room.t1tip2 || null;
  themeRoom(K, st.floor);
  document.body.classList.toggle('t1riddle', !!room.t1riddle);
  if (room.boss && R.carryHearts != null) { S.hearts = Math.min(K.STAT.maxHearts, Math.max(3, R.carryHearts)); K.drawHearts(); }
  R.carryHearts = null;
  if (!restart) { R.killsRewarded = 0; R.enemies0 = K.enemies().filter(e => !e.optional).length; }
  if (R.resumeHearts != null && !room.boss) { S.hearts = Math.max(1, Math.min(R.resumeHearts, K.STAT.maxHearts)); K.drawHearts(); }
  R.resumeHearts = null;
  if (room.t1altar) { altar = buildAltar(K, { ...room.t1altar }); const used = st.altar && st.altar[room.id]; if (used != null) altar.left = used; if (altar.left <= 0) altar.orb.material.emissiveIntensity = 0.15; }
  if (!st.pending) {
    if (m.kind === 'landing') { st.phase = st.pos.row >= 0 ? 'map' : 'landing'; }
    else st.phase = 'room';
    st.hearts = S.hearts; st.stats.deepest = Math.max(st.stats.deepest, st.floor);
    save();
  }
  if (m.kind === 'landing' && m.floor > 1 && !restart && !R.warned['f' + m.floor]) { R.warned['f' + m.floor] = 1; SND.floor(K); }
  // 쉼터 칸: 모래는 T1 몫이라 들어서면 가득 (T4 모닥불은 하트·유물 강화만 — 11/15 합친 판 직접 플레이에서 모래가 안 차서)
  if (m.kind === 'node' && m.type === 'guard' && !room.boss && st.sand < SAND.guardMin) { const got = addSand(SAND.guardMin - st.sand, 'guard'); if (got > 0.05) setTimeout(() => { if (K.S.room === room) K.toast($t('문지기 앞 — 모래를 {0}초까지 채웠어요', SAND.guardMin), 2.4); }, 900); }
  if (m.kind === 'node' && m.type === 'rest' && !restart && st.sand < sandMax()) { const got = addSand(sandMax(), 'rest'); if (got > 0.05) K.toast($t('모닥불 곁에서 모래가 차올라요 (+{0}초)', got.toFixed(1)), 2); }
  EXT.emit('roomEnter', room, m, st);
});
EXT.on('update', dt => {
  if (UI.open || R.waiting) { K.freeze(true); const tr = K.S.trans; if (tr && !tr.loaded) tr.t = Math.min(tr.t, 0.3); return; }
  if (R.mode !== 'run' || !R.cur || !st) return;
  const S = K.S, m = R.cur.t1;
  if (R.trapReset && !S.down) { // 함정 방: 맞으면 처음부터 — 실패 횟수와 이미 열린 안내는 이어 간다 (loadRoom이 0으로 되돌려서 안내가 안 열렸음)
    R.trapReset = false; const fails = S.roomFails, tipShown = S.tipShown;
    K.restartRoom(false); S.roomFails = fails;
    if (tipShown && S.room.tip) { S.tipShown = true; K.hud.hint.textContent = $t(S.room.tip); K.hud.hint.classList.add('tip'); }
    K.toast($t('함정 방은 맞으면 처음부터예요'), 2.2); return;
  }
  st.stats.time += dt;
  R.saveT = (R.saveT || 0) + dt; if (R.saveT > 3) { R.saveT = 0; saveLive(); }
  if (S.got.size > R.gotN) { // main.js의 "모래시계 조각 n / 튜토리얼 합계" 알림 대신 (런에서는 그 합계가 틀림)
    const got = addSand(SAND.shard * (S.got.size - R.gotN), 'shard'); R.gotN = S.got.size;
    K.toast($t('모래시계 조각 — 모래 +{0}초', (Math.round(got * 10) / 10)), 1.6);
  }
  const boss = R.cur.boss && K.bosses[0];
  if (boss) { if (R.bossHp != null && boss.hp < R.bossHp) { addSand(SAND.bossHit * (R.bossHp - boss.hp), 'boss'); } R.bossHp = boss.hp; } else R.bossHp = null;
  if (m.kind === 'node' && !S.trans && !S.down && S.falling <= 0) {
    if (S.era === 'past') {
      const d = dt * (EXT.stats.sandDrain ?? 1) * (R.cur.boss ? SAND.bossDrain : 1);
      st.sand = Math.max(0, st.sand - d); st.stats.sandUsed += d;
      if (st.sand < SAND.low && st.sand > 0) { R.lowT -= dt; if (R.lowT <= 0) { R.lowT = st.sand < 2 ? 0.25 : 0.5; SND.low(K); } }
      if (st.sand <= 0) forceToday();
    } else if (st.sand < SAND.reserve) st.sand = Math.min(SAND.reserve, st.sand + SAND.trickle * dt);
  }
  // 이어 붙인 방: 지금 있는 조각의 안내로 바꾼다 (두 번 실패하면 그 조각의 tip)
  const parts = R.cur.t1parts;
  if (parts && parts.length > 1) {
    const ci = K.cellOf(S.p.x), cj = K.cellOf(S.p.z);
    const k = parts.findIndex(p => ci >= p.x && ci < p.x + p.w && cj >= p.y && cj < p.y + p.h);
    if (k >= 0 && k !== R.part) {
      const first = R.part < 0; R.part = k; const p = parts[k];
      const h0 = p.riddle || p.hint;
      if (!first && h0) { S.room.hint = h0; S.room.tip = p.riddle ? (p.hint0 || p.tip0) : p.tip; R.tip2 = p.riddle && p.hint0 ? p.tip0 : null; R.tip2shown = false; S.room.gateTip = p.gateTip || S.room.gateTip; S.tipShown = false; S.roomFails = 0; K.hud.hint.textContent = $t(h0); K.hud.hint.classList.remove('tip'); }
    }
  }
  // 안내 셋째 단계: 네 번 실패하면 조각의 tip
  if (R.tip2 && !R.tip2shown && S.roomFails >= 4) { R.tip2shown = true; K.hud.hint.textContent = $t(R.tip2); K.hud.hint.classList.add('tip'); }
});
EXT.on('frame', dt => {
  if (R.mode === 'run' && st) { drawSand(dt); if (R.cur) { applyGrade(K, st.floor); ambient(K, st.floor, dt); } }
  if (altar && altar.spin) altar.spin(dt);
});
// 제단 칸은 두 시대 모두 막힘 (위에 올라서지 않게)
EXT.solidAt.push((era, i, j) => (altar && i === altar.i && j === altar.j ? true : undefined));
// 모래가 없으면 어제로 못 간다 (키를 먹는다 — 오늘에서는 reserve까지 천천히 차오름)
addEventListener('keydown', e => {
  if (!K || UI.open || R.mode !== 'run' || !st || !R.cur || R.cur.t1.kind !== 'node') return;
  const S = K.S; if (S.hold || e.repeat) return;
  const code = e.code || (e.key === 'Shift' ? 'ShiftLeft' : (e.key || '').toLowerCase() === 'l' ? 'KeyL' : '');
  if (code !== 'ShiftLeft' && code !== 'ShiftRight' && code !== 'KeyL') return;
  if (S.era === 'now' && st.sand < SAND.enterMin) {
    e.preventDefault(); e.stopImmediatePropagation();
    if (S.shiftCd <= 0) { K.toast($t('모래가 없어요 — 오늘에 있으면 조금씩 차올라요')); SND.deny(K); S.shiftCd = 0.25; }
  }
}, true);
EXT.on('exit', room => {
  cleanBest(room.id);
  if (R.mode !== 'run' || !st || !room.t1) return;
  const m = room.t1, S = K.S;
  if (m.kind === 'node') {
    st.stats.rooms++;
    st.visited.push([m.row, m.col]);
    if (CHALLENGE.has(m.type)) addSand(FLOORS[st.floor].clear + (m.type === 'elite' || m.type === 'guard' ? SAND.elite : 0), 'clear');
    st.mem += m.type === 'guard' ? 3 : m.type === 'elite' ? 2 : CHALLENGE.has(m.type) ? 1 : 0;
    EXT.emit('roomClear', room, m, st);
    if (m.type === 'boss') { endRun('win'); return; }
    // 3층 문지기를 넘으면 지도 없이 곧장 성채의 심장으로 (유물을 든 채)
    if (m.type === 'guard' && R.rows && R.rows[m.row + 1] && R.rows[m.row + 1][0] && R.rows[m.row + 1][0].type === 'boss') {
      const bossNode = R.rows[m.row + 1][0];
      st.pos = { row: bossNode.row, col: bossNode.col };
      R.next = buildNodeRoom(bossNode);
      st.phase = 'room'; st.hearts = S.hearts; save();
      reward(m, null);
      return;
    }
    if (m.type === 'guard') {
      st.floor++; st.pos = { row: -1, col: 0 }; st.visited = []; st.phase = 'landing'; st.recipe = null;
      R.rows = genFloor(st.seed, st.floor, EXTRA_TYPES);
      addSand(SAND.floorBonus, 'floor');
      S.hearts = Math.min(K.STAT.maxHearts, S.hearts + 1); K.drawHearts();
      st.hearts = S.hearts;
      R.next = landing(st.floor);
      save();
      EXT.emit('floorStart', st.floor, st);
      reward(m, null);
      return;
    }
    if (m.type === 'elite') { reward(m, openMap); return; }
  }
  openMap();
});
// 정예·문지기 보상: T4가 있으면 유물·축복 셋 중 하나 고르기 창(EXT.t4.openPick → Promise). 그동안 세상은 멈춘다(R.waiting)
function reward(m, then) {
  const t4 = T4();
  if (!t4 || !t4.openPick) { if (then) then(); return; }
  R.waiting = true; K.freeze(true);
  const done = () => { R.waiting = false; save(); if (then) then(); else K.freeze(false); };
  try { Promise.resolve(t4.openPick({ count: 3, tier: st.floor, title: m.type === 'guard' ? $t('문지기를 넘었어요 — 하나를 고르세요') : $t('정예를 쓰러뜨렸어요 — 하나를 고르세요') })).catch(e => console.error('[T1] t4 openPick', e)).then(done); } catch (e) { console.error(e); done(); }
}
EXT.on('nextRoom', () => {
  if (R.mode !== 'run' || !st) return undefined;
  const r = R.next; R.next = null;
  R.carryHearts = K.S.hearts; // 성채지기 방은 main.js가 하트를 가득 채우는데, 런에서는 들고 온 하트로(최소 3)
  return r || landing(st.floor, { label: N('이어하기') });
});
EXT.on('death', () => {
  if (R.mode !== 'run' || !st || st.pending) return undefined;
  endRun('dead');
  return true;
});
// 2차: 방 안에서도 하트·모래를 저장(맞을 때·처치할 때·3초마다). 전엔 방에 들어올 때만 저장해서, 창을 닫았다 열면 들어올 때의 하트·모래로 되돌아가는 구멍이 있었다
function saveLive() { if (R.mode !== 'run' || !st || st.pending || !R.cur) return; st.hearts = K.S.hearts; save(); }
EXT.on('hurt', () => { if (R.mode === 'run' && st) { st.stats.hurts++; saveLive(); if (R.cur && R.cur.t1trap) R.trapReset = true; } });
EXT.on('shift', () => { if (R.mode === 'run' && st) st.stats.shifts++; });
EXT.on('kill', foe => {
  if (R.mode !== 'run' || !st || !R.cur || R.cur.t1.kind !== 'node') return;
  st.stats.kills++;
  if (R.killsRewarded < R.enemies0) { R.killsRewarded++; addSand(SAND.kill, 'kill'); }
  saveLive();
});
EXT.on('prompt', () => {
  if (!altar || !nearAltar()) return undefined;
  return altar.kind === 'shop' ? $t('E 하트 1개 사기 (모래 {0}초) · 남은 {1}번', SHOP_COST, altar.left) : $t('E 모닥불에서 쉬기 (하트 +2, 모래 가득)');
});
EXT.on('interact', () => (altar && nearAltar() ? useAltar() : undefined));
// 튜토리얼 끝: 깼다고 기억하고, 끝 화면에 "런 시작"
EXT.on('end', () => {
  if (R.mode === 'run') return;
  ls.set(KEY.tut, 1);
  const inner = document.querySelector('#endCard .inner');
  if (!inner) return;
  const old = inner.querySelector('.t1-endrun'); if (old) old.remove();
  const box = document.createElement('div');
  box.className = 't1-endrun';
  box.innerHTML = `<div>${$t('튜토리얼 끝! 이제 매번 달라지는 성채를 세 층 내려가요.')}</div><button class="t1-btn yk-btn">${$t('런 시작')}</button>`;
  const stats = document.getElementById('endStats');
  inner.insertBefore(box, stats ? stats.nextSibling : null);
  box.querySelector('button').addEventListener('click', () => startRoomNow(enterRun(newSeed())));
});

/* ───────── T4에 내주는 손잡이 (docs/roguelike/t1.md) ───────── */
EXT.run = {
  get state() { return st; },
  active: () => R.mode === 'run' && !!st && !st.pending,
  sand: () => (st ? st.sand : 0),
  sandMax,
  addSand: (n, why = 'item') => addSand(n, why),
  setSand(v) { if (st) st.sand = Math.max(0, Math.min(sandMax(), v)); },
  get floor() { return st ? st.floor : 0; }, // 숫자 (T4 rooms.js가 EXT.run.floor를 값으로 씀)
  seed: () => (st ? st.seed : null),
  node: () => (R.cur && R.cur.t1) || null,
  map: () => R.rows,
  rng: (...tags) => makeRng(st ? st.seed : 'none', 't4', ...tags),
  heal(n = 1) { const S = K.S; const h0 = S.hearts; S.hearts = Math.min(K.STAT.maxHearts, S.hearts + n); K.drawHearts(); return S.hearts - h0; },
  // fn = (ctx) => 방 데이터, 또는 T4 꼴 { track, make(opts) → 방 데이터, decorate(room, opts) }
  registerRoomType(type, fn, m) {
    ROOMTYPES[type] = fn;
    if (fn && typeof fn === 'object' && !m && fn.meta) m = fn.meta;
    if (fn && typeof fn === 'object' && !m && T4_DESC[type]) m = { desc: fn.desc || T4_DESC[type] };
    if (m) { TYPES[type] = { ...(TYPES[type] || { icon: '?', name: type, desc: '', color: '#ccc' }), ...m }; if (m.rows && !['treasure', 'shop', 'rest', 'combat', 'puzzle', 'elite', 'guard', 'boss'].includes(type)) EXTRA_TYPES[type] = { rows: m.rows, weight: m.weight ?? 1 }; }
  },
  meta: { get: meta, add(n) { const M = meta(); M.memory += n; ls.set(KEY.meta, M); return M.memory; }, spend(n) { const M = meta(); if (M.memory < n) return false; M.memory -= n; ls.set(KEY.meta, M); return true; } },
  save,
  start(seed) { startRoomNow(enterRun(seed || newSeed())); },
  types: TYPES, FLOORS, SAND, ROWS,
  // 시험용
  _dev: {
    R, library: () => library(EXT), buildNodeRoom, genFloor, openMap, endRun, showMenu, typeMeta, addSand, previewNode, nodeInfo,
    // 시험용: 런을 시작(또는 지금 런에서) f층의 type 칸으로 바로 간다. 예) __yk.ext.run._dev.jump(3, 'boss')
    jump(floor = 1, type = 'combat', seed) {
      if (!st || seed) { enterRun(seed || newSeed()); }
      UI.close(true);
      st.floor = floor; R.rows = genFloor(st.seed, floor, EXTRA_TYPES);
      const node = R.rows.flat().find(n => n.type === type) || { type, row: type === 'boss' || type === 'guard' ? 4 : 1, col: 0 };
      st.pos = { row: node.row, col: node.col };
      startRoomNow(buildNodeRoom(node));
      return K.S.room.id;
    },
    // 시험용: 조각 하나를 런 방으로 바로 연다 (뒤집기 fa, 변형은 시드대로). 예) _dev.jumpChunk('tut-spikes', 1, 'x')
    jumpChunk(id, floor = 1, seed, fa = false) {
      if (!st || seed) enterRun(seed || newSeed());
      UI.close(true);
      const A = byId(EXT, id); if (!A) return null;
      st.floor = floor; R.rows = genFloor(st.seed, floor, EXTRA_TYPES);
      const node = { type: A.tags.includes('puzzle') && !A.tags.includes('combat') ? 'puzzle' : 'combat', row: 1, col: 0 };
      st.pos = { row: 1, col: 0 }; st.recipe = { a: id, fa, b: null, fb: false, dir: null, tier: A.tier || 1, type: node.type };
      startRoomNow(buildNodeRoom(node, true));
      return K.S.room.id;
    },
    // 시드 여러 개로 세 층의 모든 칸을 만들어 보고 대강의 풀림 검사 (런 상태는 그대로 돌려놓음)
    sweep(seeds = 20, load = false) {
      const keep = st, out = { rooms: 0, joined: 0, fail: [], chunks: {}, types: {}, sizes: [] };
      for (let s = 1; s <= seeds; s++) {
        st = freshState('sw' + s);
        for (let f = 1; f <= 3; f++) {
          st.floor = f;
          const rows = genFloor(st.seed, f, EXTRA_TYPES);
          for (let r = 0; r < rows.length - 1; r++) for (const n of rows[r]) { if (rows[r + 1].length > 1) { out.decisions = (out.decisions || 0) + 1; out.choiceSum = (out.choiceSum || 0) + n.next.length; if (n.next.length < 2) out.oneWay = (out.oneWay || 0) + 1; } }
          for (const row of rows) for (const node of row) {
            const room = buildNodeRoom(node);
            if (node.type === 'guard' && !st.recipe.b && !st.recipe.gate) out.guardSingle = (out.guardSingle || 0) + 1;
            if (CHALLENGE.has(node.type) && st.recipe && st.recipe.a) { // 2차: 줄마다 조각 단계, 1층 첫 두 줄에 혼자 나온 tier 1
              const A = byId(EXT, st.recipe.a), B = st.recipe.b && byId(EXT, st.recipe.b), k = f + '-' + node.row;
              const rs = (out.rowStats = out.rowStats || {})[k] = (out.rowStats || {})[k] || { n: 0, tier: 0, joined: 0, enemies: 0 };
              rs.n++; rs.tier += Math.max(A.tier || 1, (B && B.tier) || 0); if (B) rs.joined++; rs.enemies += (room.guards || []).length + (room.golems || []).length + (room.foes || []).length;
              if (f === 1 && node.row <= 1 && !B && (A.tier || 1) <= 1) (out.f1single1 = out.f1single1 || []).push(A.id);
            }
            out.rooms++; out.types[node.type] = (out.types[node.type] || 0) + 1;
            if (st.recipe && node.type !== 'boss') { out.chunks[st.recipe.a] = (out.chunks[st.recipe.a] || 0) + 1; if (st.recipe.b) { out.joined++; out.chunks[st.recipe.b] = (out.chunks[st.recipe.b] || 0) + 1; } }
            const chk = reachCheck(room, EXT.chars);
            out.sizes.push(room.past[0].length + 'x' + room.past.length);
            if (!chk.ok) out.fail.push([room.id, room.name, chk.why]);
            // 오늘에서 시작하는 방: 골렘 순찰이 시작 칸 5m 안에 들어오면 "서서 생각만 해도 맞는" 방
            const s0 = room.now.findIndex(r => r.includes('@')), sx = s0 >= 0 ? room.now[s0].indexOf('@') : -1;
            // 2차: 어제에서 시작해도 모래가 바닥나면 오늘로 끌려온다(가만히 있던 봇이 가시 창고에서 그렇게 죽음) → 시작 시대와 상관없이 본다
            if (sx >= 0) for (const g of room.golems || []) for (const [i, j] of g.path || []) if (Math.hypot(i - sx, j - s0) * 2 < 5) { (out.nearStart = out.nearStart || []).push([room.name, [i, j]]); break; }
            if (load) { try { K.loadRoom(room); } catch (e) { out.fail.push([room.id, 'load', String(e)]); } }
          }
        }
      }
      st = keep;
      out.sizes = [...new Set(out.sizes)];
      return out;
    },
  },
};
// (T1 런 구조·절차 생성 슬롯 끝)
