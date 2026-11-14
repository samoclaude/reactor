// Логика «Ограбления»: генератор уровней из кода комнаты, правила обнаружения, решатели и симуляция дела.
// Генератор, дверь, сейф, щиток и правила охраны перенесены из 2D-версии (heist/index.html) без изменений.
// Изменено для 3D: ориентиры берутся из набора темы и висят только на стенах комнат,
// повороты бесплатные, время идёт тактами (живой режим) или шагами (режим «Вором вслепую»).
const DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];
const VR = 2, CAM_R = 3;
export const LM = [['🖼️', 'картина'], ['🪴', 'фикус'], ['🗿', 'статуя'], ['📚', 'книги'], ['🏺', 'ваза'], ['🕰️', 'часы'], ['🎷', 'саксофон'], ['🧸', 'мишка'], ['🪞', 'зеркало'], ['🎸', 'гитара'], ['🐠', 'аквариум'], ['🦁', 'лев'], ['🛡️', 'щит'], ['🎻', 'скрипка'], ['🌵', 'кактус'], ['⚓', 'якорь'],
  ['🐟', 'рыбка'], ['🎺', 'труба'], ['🌲', 'ёлка'], ['🗽', 'статуя свободы'], ['🦚', 'павлин'], ['🏆', 'кубок'], ['🎹', 'пианино'], ['🦉', 'сова'], ['🌻', 'подсолнух'], ['🎭', 'маски'], ['🕯️', 'свеча'], ['📺', 'телевизор'], ['☎️', 'телефон'], ['🧯', 'огнетушитель'], ['🦖', 'динозавр'], ['🚲', 'велосипед'], ['🎯', 'мишень'], ['🦜', 'попугай'], ['🍷', 'вино'],
  // 08.11.2026 — ориентиры новых зданий (музей, банк, офис, ювелирный дом)
  ['🐎', 'конь'], ['🐋', 'кит'], ['🐘', 'слон'], ['🗡️', 'меч'], ['☄️', 'метеорит'], ['🧶', 'прялка'], ['💰', 'сундук'], ['🔭', 'телескоп'],
  ['🏧', 'банкомат'], ['🧾', 'касса'], ['🛋️', 'диван'], ['🚰', 'кулер'], ['🚩', 'флаг'], ['🐂', 'бык'], ['☕', 'кофе'], ['🗄️', 'картотека'],
  ['🌍', 'глобус'], ['🔐', 'ячейки'], ['🖨️', 'принтер'], ['📋', 'доска'], ['📽️', 'экран'], ['🪑', 'кресло'], ['🗃️', 'стеллаж'], ['💡', 'торшер'],
  ['💍', 'витрина'], ['💠', 'колье'], ['👑', 'корона'], ['⚖️', 'весы'], ['🔍', 'лупа'], ['🍵', 'чай']];
// названия по кругу: у дел подряд здания разные (особняк, музей, банк, ювелирка, офис), начало круга — от кода комнаты
const PLACES = ['Особняк', 'Музей', 'Банк', 'Ювелирка', 'Бизнес-центр', 'Усадьба', 'Галерея', 'Казначейство', 'Дворец', 'Аукцион', 'Пентхаус', 'Яхт-клуб', 'Обсерватория', 'Хранилище', 'Бутик', 'Библиотека', 'Ипподром', 'Ломбард', 'Театр', 'Посольство'];
function hashStr(s) { let h = 2166136261 | 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h | 0; }
function RNG(s) { let h = hashStr(s); return () => { h = (h + 0x6D2B79F5) | 0; let t = Math.imul(h ^ (h >>> 15), h | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const isRotate = L => true;
const GLYPHS = ['Ѯ', 'Ѧ', 'ƛ', 'Ѭ', 'Ѫ', 'Ҩ', 'Ѿ', 'Ҋ', 'Ѣ', 'Ӭ', 'Ҿ', 'Ѩ', 'Ҕ', 'Ӄ', 'Ҁ', 'Ҵ', 'Ӡ', 'Ѻ', 'ξ', 'Ԅ', 'Ԉ', 'Ԏ', 'Ҹ', 'Ӿ'];
// лампа над панелью сейфа: цвет видит вор, что он значит — в папке штурмана. 14.11: цветов 1–4 (с дела №6 — 2, с №10 — 3,
// с №15 — 4), и правило у каждого цвета — своё на каждой попытке. Порядок — 4 символа вора по их месту в столбике (0 — самый верхний)
const LAMPS = [['green', 'зелёная', 0x39d98a], ['red', 'красная', 0xff3030], ['blue', 'синяя', 0x3d7bff], ['yellow', 'жёлтая', 0xffd23f]];
const SAFE_ORDERS = [
  [[0, 1, 2, 3], 'сверху вниз'],
  [[3, 2, 1, 0], 'снизу вверх'],
  [[1, 2, 3, 0], 'сверху вниз, но начни со второго, а самый верхний — последним'],
  [[2, 1, 0, 3], 'снизу вверх, но начни со второго снизу, а самый нижний — последним'],
  [[2, 3, 0, 1], 'сначала два нижних, потом два верхних (каждую пару — сверху вниз)'],
  [[0, 2, 1, 3], 'через один: первый, третий, второй, четвёртый (считая сверху)'],
];
// 14.11: в «похожих» столбиках по 3 символа вора (с дела №6 — в двух, с №12 — во всех остальных), в прочих — 0–2;
// столбик, где их 4, — всегда один
function safeFor(seed, L, att) {
  const r = RNG(seed + '$' + L + '$' + att), maxStrikes = L >= 5 ? 2 : 3;
  const sh = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const nl = L < 5 ? 1 : L < 9 ? 2 : L < 14 ? 3 : 4, near = L < 5 ? 0 : L < 11 ? 2 : 4;
  const rules = nl === 1 ? [0] : sh(nl === 2 ? [0, 1] : [0, 1, 2, 3, 4, 5]).slice(0, nl), li = Math.floor(r() * nl);
  const tc = Math.floor(r() * 5), target = sh(GLYPHS.slice()).slice(0, 6);
  const pick = sh([0, 1, 2, 3, 4, 5]).slice(0, 4).sort((a, b) => a - b).map(i => target[i]);
  const decoys = sh(GLYPHS.filter(g => !target.includes(g))).slice(0, 2), shown = pick.concat(decoys);
  const other = GLYPHS.filter(g => !shown.includes(g)), nearSet = sh([0, 1, 2, 3, 4].filter(c => c !== tc)).slice(0, near);
  const cols = [0, 1, 2, 3, 4].map(c => {
    if (c === tc) return target;
    const k = nearSet.includes(c) ? 3 : Math.floor(r() * 3);
    return sh(sh(shown.slice()).slice(0, k).concat(sh(other.slice()).slice(0, 6 - k)));
  });
  sh(shown);
  const seq = SAFE_ORDERS[rules[li]][0].map(i => pick[i]);
  return { cols, tc, shown, lamp: LAMPS[li][0], lamps: rules.map((ru, i) => [i, ru]), maxStrikes, order: seq.map(g => shown.indexOf(g)) };
}
const DCOL = [['🔴', 'красная', '#FF4B4B'], ['🔵', 'синяя', '#4B8BFF'], ['🟢', 'зелёная', '#39D98A'], ['🟡', 'жёлтая', '#FFD23F']];
const SHAPES = [['★', 'звезда'], ['●', 'круг'], ['▲', 'треугольник']];
const ARW = ['↑', '→', '↓', '←'], ARWN = ['север', 'восток', 'юг', 'запад'], REL = ['вперёд', 'вправо', 'назад', 'влево'], RELA = ['⬆', '➡', '⬇', '⬅'];
const WCOL = [['красный', '#FF4B4B'], ['синий', '#3D7BFF'], ['жёлтый', '#FFD23F'], ['белый', '#F4F4F4'], ['чёрный', '#262626']];
// с дела №8 (14.11) тип замка свой у каждой попытки (att), на делах 6 и 7 — свой замок дела, раньше — цифры
function doorTypeOf(seed, L, att) { if (L < 5) return 'digits'; if (L === 5) return 'colors'; if (L === 6) return 'arrows'; return ['digits', 'colors', 'arrows'][(hashStr(seed + '#dt' + L + (att == null ? '' : '#' + att)) >>> 0) % 3]; }
// door code: one half of the information is with the thief, the other half in the navigator's documents
function doorFor(seed, L, att) {
  const r = RNG(seed + '%' + L + '%' + att), type = doorTypeOf(seed, L, L >= 7 ? att : null);
  if (type === 'colors') {
    const lamps = [0, 1, 2, 3].map(() => Math.floor(r() * 4)), shape = Math.floor(r() * 3);
    const table = [0, 1, 2].map(() => { const p = [0, 1, 2, 3]; for (let i = 3; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } return p; });
    return { type, lamps, shape, table, code: lamps.map(c => table[shape][c]).join(''), len: 4 };
  }
  if (type === 'arrows') {
    const schemes = [0, 1].map(() => [0, 1, 2, 3].map(() => Math.floor(r() * 4))), which = Math.floor(r() * 2);
    return { type, schemes, which, code: schemes[which].join(''), len: 4 };
  }
  let serial = ''; for (let i = 0; i < 6; i++) serial += Math.floor(r() * 10);
  const pos = []; while (pos.length < 3) { const k = Math.floor(r() * 6); if (!pos.includes(k)) pos.push(k); }
  return { type: 'digits', serial, pos, code: pos.map(k => serial[k]).join(''), len: 3 };
}
// laser barrier panel: the thief sees the wires, the navigator has the rules and the panel number.
// 14.11: правила — свои у каждой попытки. Вид прежний: по числу проводов — пункты сверху вниз, первый подходящий — ответ,
// но цвета, номера проводов и чётность в пунктах случайные. С дела №12 в папке 2 серии правил, с №17 — 3;
// какая нужна — буква в номере щитка (ЩБ-473 — серия Б), номер видит только вор
const WNAME = ['красный', 'синий', 'жёлтый', 'белый', 'чёрный'], WGEN = ['красных', 'синих', 'жёлтых', 'белых', 'чёрных'];
const ORD = ['первый', 'второй', 'третий', 'четвёртый', 'пятый', 'шестой'], SERIES = ['А', 'Б', 'В'];
// условие пункта: k — вид, c и c2 — цвета, p — чётность последней цифры номера (0 — не важна, 1 — чётная, 2 — нечётная)
function wCond(q, w, digit) {
  const n = w.length, cnt = c => { let m = 0; for (const x of w) if (x === c) m++; return m; };
  let ok = true;
  if (q.k === 'none') ok = !cnt(q.c);
  else if (q.k === 'one') ok = cnt(q.c) === 1;
  else if (q.k === 'many') ok = cnt(q.c) > 1;
  else if (q.k === 'first') ok = w[0] === q.c;
  else if (q.k === 'last') ok = w[n - 1] === q.c;
  else if (q.k === 'more') ok = cnt(q.c) > cnt(q.c2);
  else if (q.k === 'pair') ok = w.some((x, i) => i > 0 && x === w[i - 1]);
  else if (q.k === 'ends') ok = w[0] === w[n - 1];
  return ok && (!q.p || (digit % 2 === 0) === (q.p === 1));
}
// что резать: a.p — номер провода сверху (−1 — последний) или a.f / a.l — первый / последний провод цвета a.c
const wAct = (a, w) => a.f ? w.indexOf(a.c) : a.l ? w.lastIndexOf(a.c) : a.p < 0 ? w.length + a.p : a.p;
function wireCut(tab, w, digit) { for (const it of tab) if (!it.q || wCond(it.q, w, digit)) return wAct(it.a, w); return 0; }
// таблица для n проводов: 2 пункта с условием (на 3 проводах) или 3, и «иначе»
function genWireTable(r, n) {
  const pick = a => a[Math.floor(r() * a.length)], col = () => Math.floor(r() * 5), pos = () => { const p = Math.floor(r() * (n + 1)); return { p: p === n ? -1 : p }; };
  const kinds = n === 3 ? ['none', 'one', 'many', 'first', 'last', 'pair', 'ends'] : ['none', 'one', 'many', 'first', 'last', 'more', 'pair', 'ends', 'par'];
  const items = [], used = new Set();
  while (items.length < (n === 3 ? 2 : 3)) {
    const k = pick(kinds), q = { k };
    if (!['pair', 'ends', 'par'].includes(k)) q.c = col();
    if (k === 'more') do q.c2 = col(); while (q.c2 === q.c);
    if (k === 'par') q.p = 1 + Math.floor(r() * 2); else if (n > 3 && r() < 0.25) q.p = 1 + Math.floor(r() * 2);
    const key = k + '/' + q.c + '/' + q.c2; if (used.has(key)) continue; used.add(key);
    // «режь первый синий» — только если синий точно есть
    const has = ['one', 'many', 'first', 'last', 'more'].includes(k);
    items.push({ q, a: has && r() < 0.5 ? (r() < 0.5 ? { f: 1, c: q.c } : { l: 1, c: q.c }) : pos() });
  }
  items.push({ q: null, a: pos() });
  return items;
}
// годится, если каждый пункт — ответ хотя бы в 5% раскладок, а один провод — не больше чем в 55%
// (перебор раскладок: на 5 и 6 проводах — каждая 3-я и 7-я, этого хватает и в разы быстрее)
function wireTableOk(tab, n) {
  const hit = new Array(tab.length).fill(0), at = new Array(n).fill(0), w = new Array(n);
  let tot = 0;
  for (let code = 0, step = n >= 6 ? 7 : n === 5 ? 3 : 1; code < 5 ** n; code += step) {
    let x = code; for (let i = 0; i < n; i++) { w[i] = x % 5; x = (x / 5) | 0; }
    for (let digit = 0; digit < 2; digit++) {
      let j = 0; while (tab[j].q && !wCond(tab[j].q, w, digit)) j++;
      hit[j]++; at[wAct(tab[j].a, w)]++; tot++;
    }
  }
  return hit.every(h => h >= tot * 0.05) && at.every(a => a <= tot * 0.55);
}
// текст пунктов для папки штурмана — из тех же данных, что проверяет логика
function wireRuleText(tab) {
  return tab.map((it, i) => {
    const a = it.a, act = 'режь ' + (a.f ? 'первый ' + WNAME[a.c] : a.l ? 'последний ' + WNAME[a.c] : a.p < 0 ? 'последний' : ORD[a.p]);
    if (!it.q) return 'Иначе ' + act + '.';
    const q = it.q, par = q.p ? 'последняя цифра номера щитка ' + (q.p === 1 ? 'чётная' : 'нечётная') : '';
    const c = q.k === 'none' ? WGEN[q.c] + ' нет' : q.k === 'one' ? WNAME[q.c] + ' провод ровно один' : q.k === 'many' ? WGEN[q.c] + ' больше одного'
      : q.k === 'first' ? 'первый провод ' + WNAME[q.c] : q.k === 'last' ? 'последний провод ' + WNAME[q.c] : q.k === 'more' ? WGEN[q.c] + ' больше, чем ' + WGEN[q.c2]
        : q.k === 'pair' ? 'два соседних провода одного цвета' : q.k === 'ends' ? 'первый и последний провод одного цвета' : par;
    return (i ? 'Иначе, если ' : 'Если ') + c + (q.p && q.k !== 'par' ? ' и ' + par : '') + ' — ' + act + '.';
  });
}
const panelCache = new Map();
function panelFor(seed, L, att) {
  const key = seed + '&' + L + '&' + att;
  if (panelCache.has(key)) return panelCache.get(key);
  const r = RNG(key);
  const rounds = L >= 20 ? 3 : L >= 12 ? 2 : 1, n = (rounds === 3 ? 5 : rounds === 2 ? 4 : 3) + Math.floor(r() * (rounds === 3 ? 2 : 3)), wires = Array.from({ length: n }, () => Math.floor(r() * 5));
  const ns = L >= 16 ? 3 : L >= 11 ? 2 : 1, si = Math.floor(r() * ns), digit = Math.floor(r() * 10), num = 'Щ' + SERIES[si] + '-' + (10 + Math.floor(r() * 90)) + digit;
  const series = [];
  for (let k = 0; k < ns; k++) {
    const rr = RNG(key + '&s' + k), tabs = {};
    for (let m = 3; m <= 6; m++) { let t = null; for (let tr = 0; tr < 60 && !t; tr++) { const c = genWireTable(rr, m); if (wireTableOk(c, m)) t = c; } tabs[m] = t || genWireTable(rr, m); }
    series.push(tabs);
  }
  const cuts = [], left = [wires.slice()];
  for (let k = 0; k < rounds; k++) { const w = left[k], c = wireCut(series[si][w.length], w, digit); cuts.push(c); left.push(w.filter((_, i) => i !== c)); }
  const out = { wires, digit, num, si, series, cuts, left, cut: cuts[0], rounds, maxStrikes: L >= 14 ? 1 : 2 };
  if (panelCache.size > 40) panelCache.clear();
  panelCache.set(key, out);
  return out;
}
// щиток видеонаблюдения: на наклейке модель и серийный номер (6 цифр), пароль (4 цифры) — по правилу модели.
// Правила у штурмана в папке, наклейка своя у каждой попытки. 14.11: моделей 8, и какое правило у какой модели —
// на каждой попытке своё (map[модель] = номер правила): наизусть не выучить
const CCTV_MODELS = ['VX-480', 'HK-21', 'DS-7200', 'ZT-9', 'AX-310', 'NV-64', 'QR-5', 'TL-880'];
const two = x => String(x).padStart(2, '0').split('').map(Number);
const CCTV_RULES = [
  [d => [d[5], d[4], d[3], d[2]], 'последние 4 цифры серийного номера задом наперёд'],
  [d => d.slice(0, 4).map(x => (x + 1) % 10), 'первые 4 цифры, к каждой прибавь 1 (9 становится 0)'],
  [d => [d[0], d[2], d[4], d[5]], '1-я, 3-я, 5-я и последняя цифры'],
  [d => [...two(d.reduce((a, b) => a + b, 0)), d[4], d[5]], 'сумма всех шести цифр (двумя цифрами, например 07) и две последние цифры'],
  [d => [d[3], d[2], d[1], d[0]], 'первые 4 цифры задом наперёд'],
  [d => d.slice(2).map(x => (x + 9) % 10), 'последние 4 цифры, из каждой вычти 1 (0 становится 9)'],
  [d => [d[1], d[3], d[5], d[0]], '2-я, 4-я, 6-я и потом 1-я цифры'],
  [d => [...two(d[0] + d[1] + d[2]), ...two(d[3] + d[4] + d[5])], 'сумма первых трёх цифр и сумма последних трёх (каждая двумя цифрами, например 07)'],
];
const cctvRuleText = i => CCTV_RULES[i][1];
function cctvFor(seed, L, att) {
  const r = RNG(seed + '#' + L + '#' + att), m = Math.floor(r() * CCTV_MODELS.length);
  let sn = ''; for (let i = 0; i < 6; i++) sn += Math.floor(r() * 10);
  const map = CCTV_MODELS.map((_, i) => i); for (let i = map.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [map[i], map[j]] = [map[j], map[i]]; }
  return { model: CCTV_MODELS[m], m, sn, map, pass: CCTV_RULES[map[m]][0](sn.split('').map(Number)).join(''), maxStrikes: 2 };
}
function diff(L) {
  return {
    cw: L < 1 ? 3 : L < 4 ? 4 : L < 10 ? 5 : L < 14 ? 6 : 7, ch: L < 1 ? 5 : L < 4 ? 6 : L < 10 ? 7 : L < 14 ? 8 : 9,
    lasers: L === 0 ? 2 : L < 3 ? 3 : L < 10 ? 4 : 6,
    blink: L === 0 ? 0 : L < 3 ? 2 : L < 10 ? Math.min(4, 2 + Math.floor(L / 4)) : 5,
    lock: L >= 2, safe: L >= 3, gate: L >= 8, hide: L >= 12, dupes: L >= 2, flicker: L >= 6, vr: L >= 6 ? 3 : 2, camr: L >= 6 ? 4 : 3, vis: L >= 8 ? 1.6 : 2.45, timer: L >= 1,
    guards: L < 3 ? 0 : L < 4 ? 1 : L < 5 ? 2 : L < 8 ? 3 : L < 9 ? 2 : L < 14 ? 3 : 4,   // дела 5–8 плотнее (15.11): №5 — 2, №6–8 — 3
    cams: L < 4 ? 0 : L < 8 ? 1 : L < 14 ? 2 : 3, cctv: L >= 10,
    stains: L < 7 ? 0 : L < 12 ? 1 : 2,
    pings: L < 3 ? 2 : L < 10 ? 1 : L < 12 ? 0 : 1,
    rotate: isRotate(L)
  };
}

/* ---------- темы интерьера: у каждой свой набор ориентиров (индексы в LM) ---------- */
// ровно 14 ориентиров у каждой темы: перемешивание тратит столько же случайных чисел, планировка дел не зависит от здания
export const THEMES = {
  mansion: { id: 'mansion', name: 'особняк', lm: [0, 1, 2, 3, 4, 5, 8, 11, 12, 13, 22, 23, 26, 30], places: ['Особняк', 'Усадьба', 'Дворец', 'Яхт-клуб', 'Ипподром'] },
  museum: { id: 'museum', name: 'музей', lm: [0, 2, 4, 12, 25, 30, 35, 36, 37, 38, 39, 40, 41, 42], places: ['Музей', 'Галерея', 'Обсерватория', 'Библиотека', 'Театр'] },
  bank: { id: 'bank', name: 'банк', lm: [43, 1, 5, 0, 11, 44, 45, 46, 47, 48, 49, 50, 51, 52], places: ['Банк', 'Казначейство', 'Хранилище', 'Ломбард'] },
  office: { id: 'office', name: 'офис', lm: [46, 53, 10, 14, 32, 27, 45, 49, 54, 55, 31, 56, 57, 58], places: ['Бизнес-центр', 'Пентхаус', 'Посольство'] },
  jewelry: { id: 'jewelry', name: 'ювелирный дом', lm: [8, 59, 60, 61, 20, 5, 4, 45, 56, 26, 62, 63, 64, 0], places: ['Ювелирка', 'Аукцион', 'Бутик'] }
};
export function themeOf(place) { for (const k in THEMES) if (THEMES[k].places.includes(place)) return THEMES[k]; return THEMES.mansion; }
const levelCache = new Map();
function getLevel(seed, L) {
  const k = seed + '|' + L;
  // до 1500 строгих попыток: на деле №10 попытка удаётся с вероятностью ~0,9%, в 200 не укладывался каждый шестой код (1 охранник вместо 3),
  // на №9 — каждый двадцатый; в 1500 — ~1 код из миллиона (замер на 4000 кодов и расчёт); упрощённые — как раньше, с tr 200
  if (!levelCache.has(k)) { let lv = null; for (let tr = 0; tr < 1500 && !lv; tr++) lv = tryGen(seed, L, tr, 0); for (let tr = 200; tr < 230 && !lv; tr++) lv = tryGen(seed, L, tr, tr >= 218 ? 2 : 1); if (lv) { addHides(lv); lv.home = lv.S; lv.lmStarts = lv.starts.map(q => q.s).concat(lv.S); } levelCache.set(k, lv); }
  return levelCache.get(k);
}
// попытка дела (фаза 4, 15.11): то же здание и те же задачи, но охрана, камеры, лазеры, записка, щитки и укрытия — свои у каждой попытки.
// Место старта — из всех подходящих комнат здания вразнобой (startCells, placeOf), расстановка строится вокруг него по правилам генератора.
// Попытка 0 и дело №1 — исходная расстановка; не вышла за 40 проб — тоже она (старт тогда из мест фазы 1). Всё из кода, дела и номера попытки — у вора и штурмана одинаково
const attCache = new Map();
// места старта попыток: все комнаты здания не ближе 4 шагов к сейфу, по эту сторону барьера, не у ориентиров (дела 4+, как у мест фазы 1)
function startCells(base) {
  if (base._sc) return base._sc;
  const { W, H, g, L } = base, dG = bfs(base, base.gem, null, true), dh = bfs(base, base.home, base.gate >= 0 ? new Set([base.gate]) : null, true), out = [];
  for (let y = 1; y < H; y += 2) for (let x = 1; x < W; x += 2) {
    const c = y * W + x;
    if (!g[c] || c === base.E || dG[c] < 4 || dh[c] < 0) continue;
    if (L >= 3 && c !== base.home && Object.keys(base.deco).some(q => Math.max(Math.abs(q % W - x), Math.abs(((q / W) | 0) - y)) <= 1)) continue;
    out.push(c);
  }
  Object.defineProperty(base, '_sc', { value: out.length ? out : [base.home] });
  return base._sc;
}
function levelFor(seed, L, att) {
  const base = getLevel(seed, L); att = att | 0;
  if (!base || !att || L === 0 || !base._b) return base;
  const k = seed + '|' + L + '|' + att;
  if (attCache.has(k)) return attCache.get(k);
  const B = base._b, sc = startCells(base), avoid = new Set([base.note, base.panel, base.cctv].filter(c => c >= 0));
  const st = { s: sc[placeOf(seed + '@s' + L, sc.length, att)], f: Math.floor(RNG(k + '|f')() * 4), avoid };
  let lv = null;
  for (let i = 0; i < 40 && !lv; i++) lv = arrange(B.lv, B, RNG(k + '|p' + i), B.easy, k + '|' + i, st);
  // home и lmStarts — от здания: двери-обманки и стороны ориентиров у всех попыток одни
  if (lv) { lv.att = att; lv.home = base.home; lv.lmStarts = base.lmStarts; addHides(lv); } else lv = base;
  if (attCache.size >= 8) attCache.delete(attCache.keys().next().value);
  attCache.set(k, lv);
  return lv;
}
function bfs(lv, src, blocked, doorOpen) {
  const { W, H, g } = lv, dist = new Int16Array(W * H).fill(-1), q = [src]; dist[src] = 0;
  for (let h = 0; h < q.length; h++) {
    const c = q[h], x = c % W, y = (c / W) | 0;
    for (let k = 0; k < 4; k++) {
      const nx = x + DX[k], ny = y + DY[k]; if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const n = ny * W + nx; if (!g[n] || dist[n] >= 0 || (blocked && blocked.has(n)) || (n === lv.door && !doorOpen)) continue;
      dist[n] = dist[c] + 1; q.push(n);
    }
  }
  return dist;
}
// клетки, без которых вор не дойдёт от старта до одной из целей (обход в глубину, точки сочленения): добавляет их в out
function cutCells(lv, blocked, targets, out) {
  const { W, H, g, S } = lv, N = W * H, disc = new Int32Array(N).fill(-1), low = new Int32Array(N), par = new Int32Array(N).fill(-1), it = new Uint8Array(N), has = new Uint8Array(N);
  for (const t of targets) if (t >= 0) has[t] = 1;
  let time = 0; const st = [S]; disc[S] = low[S] = time++;
  while (st.length) {
    const v = st[st.length - 1];
    if (it[v] < 4) {
      const k = it[v]++, x = v % W + DX[k], y = ((v / W) | 0) + DY[k]; if (x < 0 || y < 0 || x >= W || y >= H) continue;
      const n = y * W + x; if (!g[n] || blocked.has(n)) continue;
      if (disc[n] < 0) { disc[n] = low[n] = time++; par[n] = v; st.push(n); } else if (n !== par[v]) low[v] = Math.min(low[v], disc[n]);
    } else {
      st.pop(); const p = par[v];
      if (p >= 0) { low[p] = Math.min(low[p], low[v]); if (has[v]) { if (low[v] >= disc[p] && p !== S) out.add(p); has[p] = 1; } }
    }
  }
  return out;
}
// таймер дела: от длины пути шагами и от того, что надо сделать по дороге (дверь, сейф, щиток, взлом камер)
function limitFor(lv, n) {
  const L = lv.L, per = L < 3 ? Math.max(2, 2.6 - L * 0.04) : L < 12 ? 2 : L < 16 ? 1.8 : L < 18 ? 1.65 : 1.55;
  return diff(L).timer ? Math.round((30 + n * per + (lv.door >= 0 ? (L < 7 && lv.doorType === 'digits' ? 20 : 30) : 0) + (lv.safe ? (L < 8 ? 20 : 35) : 0) + (lv.gate >= 0 ? (L >= 20 ? 75 : L >= 12 ? 55 : 35) : 0) + (lv.cctv >= 0 ? 35 : 0)) / 5) * 5 : 0;
}
// самый длинный путь шагами, который ещё берём (дальше дело слишком долгое)
const capOf = L => L < 10 ? Math.min(160, 48 + L * 12) : L < 14 ? 190 : 230;
function tryGen(seed, L, tr, easy) {
  const r = RNG(seed + '|' + L + '|' + tr), d = diff(L);
  if (easy) { d.stains = Math.min(d.stains, 1); d.guards = Math.min(d.guards, easy > 1 ? 0 : 1); d.cams = Math.min(d.cams, easy > 1 ? 0 : 1); d.blink = Math.min(d.blink, easy > 1 ? 1 : 2); }
  const cw = d.cw, ch = d.ch, W = 2 * cw + 1, H = 2 * ch + 1, N = W * H;
  const g = new Uint8Array(N), id = (x, y) => y * W + x;
  const sc = L === 0 ? [0, ch - 1] : [Math.floor(r() * cw), Math.floor(r() * ch)];
  const vis = new Uint8Array(cw * ch), stack = [sc];
  vis[sc[1] * cw + sc[0]] = 1; g[id(2 * sc[0] + 1, 2 * sc[1] + 1)] = 1;
  while (stack.length) {
    const [cx, cy] = stack[stack.length - 1], opts = [];
    for (let k = 0; k < 4; k++) { const nx = cx + DX[k], ny = cy + DY[k]; if (nx >= 0 && ny >= 0 && nx < cw && ny < ch && !vis[ny * cw + nx]) opts.push(k); }
    if (!opts.length) { stack.pop(); continue; }
    const k = opts[Math.floor(r() * opts.length)], nx = cx + DX[k], ny = cy + DY[k];
    vis[ny * cw + nx] = 1; g[id(2 * cx + 1 + DX[k], 2 * cy + 1 + DY[k])] = 1; g[id(2 * nx + 1, 2 * ny + 1)] = 1; stack.push([nx, ny]);
  }
  const deg = (cx, cy) => { let c = 0; for (let k = 0; k < 4; k++) if (g[id(2 * cx + 1 + DX[k], 2 * cy + 1 + DY[k])]) c++; return c; };
  for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) {
    if (deg(cx, cy) !== 1 || r() > 0.7) continue;
    const opts = []; for (let k = 0; k < 4; k++) { const nx = cx + DX[k], ny = cy + DY[k]; if (nx >= 0 && ny >= 0 && nx < cw && ny < ch && !g[id(2 * cx + 1 + DX[k], 2 * cy + 1 + DY[k])]) opts.push(k); }
    if (opts.length) { const k = opts[Math.floor(r() * opts.length)]; g[id(2 * cx + 1 + DX[k], 2 * cy + 1 + DY[k])] = 1; }
  }
  const lv = { L, seed, W, H, g, deco: {}, S: id(2 * sc[0] + 1, 2 * sc[1] + 1), E: id(W - 2, 1), face0: L === 0 ? 0 : Math.floor(r() * 4), gem: -1, door: -1, note: -1, lasers: [], guards: [], cams: [], rotate: d.rotate, pings: d.pings, stains: [], gate: -1, panel: -1, cctv: -1, hide: d.hide, doorType: doorTypeOf(seed, L), safe: d.safe, flicker: d.flicker, vis: d.vis, vr: d.vr, camr: d.camr, limit: 0, name: PLACES[(L + (hashStr(seed.split('~')[0]) >>> 0)) % PLACES.length], best: 0 };
  const dS = bfs(lv, lv.S, null, true);
  if (L > 0) {
    // exit: a random cell among the far half from the start
    const cells = []; for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (t !== lv.S) cells.push(t); }
    cells.sort((a, b) => dS[b] - dS[a]); const far = cells.slice(0, Math.max(1, Math.floor(cells.length * 0.35)));
    lv.E = far[Math.floor(r() * far.length)];
  }
  const dE = bfs(lv, lv.E, null, true);
  const dead = [];
  for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (deg(cx, cy) === 1 && t !== lv.S && t !== lv.E) dead.push(t); }
  if (!dead.length) return null;
  let best = -1;
  for (const t of dead) { const v = Math.min(dS[t], dE[t]); if (v > best) { best = v; lv.gem = t; } }
  if (best < 4) return null;
  if (d.lock) {
    const gx = lv.gem % W, gy = (lv.gem / W) | 0;
    for (let k = 0; k < 4; k++) { const e = id(gx + DX[k], gy + DY[k]); if (g[e]) lv.door = e; }
  }
  if (d.gate && lv.door >= 0) {
    // the barrier sits on a tile every route to the vault has to cross; the panel is in a dead end on this side of it
    const dsx = bfs(lv, lv.S, null, true), pre = lv.door + (lv.door - lv.gem);
    if (!g[pre] || dsx[pre] < 0) return null;
    const cand = []; let c = pre;
    for (let n = 0; n < 400 && c !== lv.S; n++) {
      if (dsx[c] >= 3 && c !== lv.E) { const t = bfs(lv, lv.S, new Set([c]), true); if (t[pre] < 0 || c === pre) cand.push(c); }
      const x = c % W, y = (c / W) | 0; let nx = -1;
      for (let k = 0; k < 4; k++) { const q = id(x + DX[k], y + DY[k]); if (x + DX[k] >= 0 && y + DY[k] >= 0 && x + DX[k] < W && y + DY[k] < H && g[q] && dsx[q] === dsx[c] - 1) { nx = q; break; } }
      if (nx < 0) break; c = nx;
    }
    if (!cand.length) return null;
    lv.gate = cand[Math.floor(r() * cand.length)];
  }
  // landmarks on walls
  const wallC = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const t = id(x, y); if (g[t]) continue;
    let nf = 0; for (let k = 0; k < 4; k++) { const nx = x + DX[k], ny = y + DY[k]; if (nx >= 0 && ny >= 0 && nx < W && ny < H && g[id(nx, ny)]) nf++; }
    if (nf) wallC.push(t);
  }
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  shuffle(wallC);
  const lmOrder = shuffle(themeOf(lv.name).lm.slice()), lmPos = [];
  // in 3D a landmark hangs on the wall of a room, so only walls next to a room cell are used
  const roomWall = t => { const x = t % W, y = (t / W) | 0; for (let k = 0; k < 4; k++) { const nx = x + DX[k], ny = y + DY[k]; if (nx >= 0 && ny >= 0 && nx < W && ny < H && nx % 2 === 1 && ny % 2 === 1 && g[id(nx, ny)]) return true; } return false; };
  for (const t of wallC.filter(roomWall)) {
    if (lmPos.length >= Math.min(lmOrder.length, Math.max(6, Math.round(wallC.length / 9)))) break;
    const x = t % W, y = (t / W) | 0;
    if (lmPos.some(p => Math.max(Math.abs(p % W - x), Math.abs(((p / W) | 0) - y)) < 2)) continue;
    if (L >= 3 && Math.max(Math.abs(lv.S % W - x), Math.abs(((lv.S / W) | 0) - y)) <= 1) continue;
    let li = lmOrder[lmPos.length % lmOrder.length];
    if (d.dupes && lmPos.length > 3 && r() < 0.3) li = lv.deco[lmPos[Math.floor(r() * lmPos.length)]];
    lv.deco[t] = li; lmPos.push(t);
  }
  if (d.dupes && lmPos.length > 4 && new Set(lmPos.map(t => lv.deco[t])).size === lmPos.length) lv.deco[lmPos[lmPos.length - 1]] = lv.deco[lmPos[0]];
  // расстановка (15.11): записка, щиток барьера, лазеры, охрана, камеры, щиток видеонаблюдения — в arrange. Не вышла — другая расстановка
  // в том же здании (раньше выбрасывалось всё дело). Дела 1–2 — одна расстановка тем же RNG: планировка как раньше (обучение)
  const B = { d, dS, dead, wallC, easy };
  for (let k = 0; k < (L < 2 ? 1 : 8); k++) {
    const a = arrange(lv, B, k ? RNG(seed + '|' + L + '|' + tr + '|a' + k) : r, easy, seed + '|' + L + '|' + tr + '|' + k);
    if (a) { Object.defineProperty(a, '_b', { value: Object.assign({ lv }, B) }); return a; }
  }
  return null;
}
// расстановка в готовом здании bld. Каждый охранник и каждая камера хоть раз видят путь вора (старт → щиток → записка → сейф → выход),
// никто не смотрит на сейф, дверь и щитки (там вор стоит долго). key — для своих RNG заходов охраны.
// st — старт попытки (фаза 4, levelFor): расстановка строится вокруг него, другие места старта не ищутся
function arrange(bld, B, r, easy, key, st) {
  const lv = Object.assign({}, bld, { note: -1, panel: -1, cctv: -1, lasers: [], guards: [], cams: [], stains: [] });
  if (st) { lv.S = st.s; lv.face0 = st.f; }
  const { L, W, H, g } = lv, { d, wallC } = B, cw = (W - 1) / 2, ch = (H - 1) / 2, id = (x, y) => y * W + x;
  const dS = st ? bfs(lv, lv.S, null, true) : B.dS, dead = st ? B.dead.filter(t => t !== lv.S) : B.dead;
  // у попытки записка и щитки по возможности не там, где были в первой попытке (st.avoid)
  const pref = a => { if (!st || !st.avoid) return a; const b = a.filter(t => !st.avoid.has(t)); return b.length ? b : a; };
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  if (lv.door >= 0) {
    const dD = bfs(lv, lv.door, null, true);
    let nb = -1;
    let nc = pref(dead.filter(t => t !== lv.gem && Math.min(dS[t], dD[t]) >= 3));
    if (st && st.avoid && nc.every(t => st.avoid.has(t))) {
      // свободный тупик только прежний — записку в другую комнату не ближе 3 шагов от старта и двери
      const rm = []; for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (t !== lv.S && t !== lv.E && t !== lv.gem && !st.avoid.has(t) && Math.min(dS[t], dD[t]) >= 3) rm.push(t); }
      if (rm.length) nc = rm;
    }
    if (nc.length) { lv.note = nc[Math.floor(r() * nc.length)]; nb = 3; }
    if (nb < 3) {
      nb = -1;
      for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (t === lv.S || t === lv.E || t === lv.gem) continue; const v = Math.min(dS[t], dD[t]) + r(); if (v > nb) { nb = v; lv.note = t; } }
    }
  }
  if (lv.gate >= 0) {
    const dg = bfs(lv, lv.S, new Set([lv.gate]), true);
    const cellsF = []; for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (t !== lv.S && t !== lv.E && t !== lv.gem && t !== lv.gate && dg[t] >= 3) cellsF.push(t); }
    const pickFar = (arr, skip) => { const c2 = arr.filter(t => t !== skip).sort((a2, b2) => dg[b2] - dg[a2]); return c2.length ? c2[Math.floor(r() * Math.max(1, Math.ceil(c2.length / 2)))] : -1; };
    if (lv.note >= 0 && (dg[lv.note] < 0 || lv.note === lv.gate)) {
      // the code note has to be on this side of the barrier
      const nd = pref(dead.filter(t => cellsF.includes(t)));
      lv.note = nd.length ? nd[Math.floor(r() * nd.length)] : pickFar(cellsF, -1);
      if (lv.note < 0) return null;
    }
    const pd = pref(dead.filter(t => t !== lv.note && cellsF.includes(t)));
    lv.panel = pd.length ? pd[Math.floor(r() * pd.length)] : pickFar(cellsF, lv.note);
    if (lv.panel < 0) return null;
  }
  const special = new Set([lv.S, lv.E, lv.gem, lv.door, lv.note, lv.gate, lv.panel].filter(x => x >= 0));
  // lasers sit in corridors between two cells
  const edges = [];
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const t = id(x, y); if (g[t] && (x % 2 === 0 || y % 2 === 0) && !special.has(t) && dS[t] > 2) edges.push(t); }
  shuffle(edges);
  const blocked = new Set();
  const okPath = () => {
    const ds = bfs(lv, lv.S, blocked, true); if (!(ds[lv.gem] >= 0 && ds[lv.E] >= 0 && (lv.note < 0 || ds[lv.note] >= 0))) return false;
    if (lv.gate < 0) return true;
    const dg = bfs(lv, lv.S, new Set([...blocked, lv.gate]), true); return dg[lv.panel] >= 0 && (lv.note < 0 || dg[lv.note] >= 0);
  };
  let ei = 0;
  for (; ei < edges.length && lv.lasers.length < d.lasers; ei++) {
    const t = edges[ei]; blocked.add(t);
    if (okPath()) lv.lasers.push({ i: t, m: 0 }); else blocked.delete(t);
  }
  const used = new Set([...special, ...lv.lasers.map(l => l.i)]);
  // путь вора без охраны (через глухие лазеры не ходит): старт → щиток → записка → сейф → выход
  const hard = new Set(lv.lasers.filter(l => l.m === 0).map(l => l.i)), reach = bfs(lv, lv.S, hard, true);
  const pathT = new Set(), walk = (a, b) => { const dd = bfs(lv, b, hard, true); let c = a; pathT.add(c); for (let n = 0; n < 400 && c !== b; n++) { const x = c % W, y = (c / W) | 0; let nx = -1; for (let k = 0; k < 4; k++) { const q = id(x + DX[k], y + DY[k]); if (x + DX[k] >= 0 && y + DY[k] >= 0 && x + DX[k] < W && y + DY[k] < H && g[q] && dd[q] === dd[c] - 1) { nx = q; break; } } if (nx < 0) break; c = nx; pathT.add(c); } };
  if (lv.panel >= 0) walk(lv.S, lv.panel);
  if (lv.note >= 0) { walk(lv.S, lv.note); walk(lv.note, lv.gem); } else walk(lv.S, lv.gem);
  walk(lv.gem, lv.E);
  // где вор стоит долго: сейф, клетка перед дверью (набирает код), щиток барьера
  const spots = [lv.safe ? lv.gem : -1, lv.door >= 0 ? lv.door + (lv.door - lv.gem) : -1, lv.panel].filter(c => c >= 0);
  const hitsPath = set => { for (const c of set) if (pathT.has(c)) return true; return false; }, onSpot = set => spots.some(c => set.has(c)) || (!!st && set.has(lv.S));   // на старт попытки тоже не смотрят
  // клетки, где охранник стоит или которые видит за свой круг
  const sees = gd => { const out = new Set(), P = gPeriod(gd); for (let t = 0; t < P; t++) { const q = guardAt(gd, t); out.add(q.i); ray(lv, q.i, q.face, lv.vr).forEach(c => out.add(c)); } return out; };
  // guards
  for (let gi = 0; gi < d.guards; gi++) {
    // единственные проходы (без клетки вор не дойдёт до нужного) — по ним охрана не ходит: раньше почти все случайные маршруты отсеивались на этом
    const base = new Set([...hard, ...lv.guards.flatMap(gd => gd.path)]), crit = cutCells(lv, base, lv.gate < 0 ? [lv.gem, lv.E, lv.note] : [lv.gem, lv.E], new Set());
    if (lv.gate >= 0) cutCells(lv, new Set([...base, lv.gate]), [lv.panel, lv.note], crit);
    const rooms = []; for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const st = id(2 * cx + 1, 2 * cy + 1); if (!used.has(st) && !crit.has(st) && dS[st] >= 6) rooms.push(st); }
    for (let at = 0; at < 100 && rooms.length; at++) {
      const st = rooms[Math.floor(r() * rooms.length)];
      const len = [4, 5, 7][Math.floor(r() * 3)], path = [st], inPath = new Set([st]);
      while (path.length < len) {
        const c = path[path.length - 1], x = c % W, y = (c / W) | 0, nb = [];
        for (let k = 0; k < 4; k++) { const n = id(x + DX[k], y + DY[k]); if (g[n] && !inPath.has(n) && !used.has(n) && !crit.has(n) && dS[n] >= 3) nb.push(n); }
        if (!nb.length) break;
        const n = nb[Math.floor(r() * nb.length)]; path.push(n); inPath.add(n);
      }
      if (path.length !== len) continue;
      // охранник хоть раз видит путь вора (или стоит на нём), на сейф, дверь и щиток не смотрит, не заперт за глухими лазерами
      if (!easy) { const sw = sees({ path, W }); if (!hitsPath(sw) || onSpot(sw) || path.every(c => reach[c] < 0)) continue; }
      // a patrol never fills the only corridor to something the thief must reach: there is always a way around it
      const gb = new Set([...lv.lasers.filter(l => l.m === 0).map(l => l.i), ...lv.guards.flatMap(gd => gd.path), ...path]);
      if (gb.has(lv.S)) continue;
      const ra = bfs(lv, lv.S, gb, true); if (ra[lv.gem] < 0 || ra[lv.E] < 0) continue;
      if (lv.gate >= 0) { gb.add(lv.gate); const rb = bfs(lv, lv.S, gb, true); if (rb[lv.panel] < 0 || (lv.note >= 0 && rb[lv.note] < 0)) continue; }
      else if (lv.note >= 0 && ra[lv.note] < 0) continue;
      path.forEach(t => used.add(t)); lv.guards.push({ path, W }); break;
    }
  }
  if (!easy && lv.guards.length < d.guards) return null;
  addSideTrips(lv, dS, used, RNG(key + '|side'));
  // заход в соседнюю комнату, откуда видно сейф, дверь или щиток, отменяем: охранник ходит только по маршруту
  for (const gd of lv.guards) if (gd.side && onSpot(sees(gd))) { delete gd.side; delete gd.end; delete gd.rep; }
  // мигающие лазеры — после охраны (15.11): не там, где ходит охрана, и не в единственном проходе, где охрана слышит шаги:
  // там вор крадётся по клетке за такт, а мигающему лазеру на шаг нужны два свободных такта подряд — живьём не пройти
  const loud = new Set(), heard = new Set();
  for (const gd of lv.guards) { const P = gPeriod(gd); for (let t = 0; t < P; t++) { const q = guardAt(gd, t).i; if (heard.has(q)) continue; heard.add(q); const dd = bfs(lv, q, null, true); for (let c = 0; c < dd.length; c++) if (dd[c] >= 0 && dd[c] <= HEAR) loud.add(c); } }
  const only = new Set();
  if (lv.guards.length) { cutCells(lv, hard, lv.gate < 0 ? [lv.gem, lv.E, lv.note] : [lv.gem, lv.E], only); if (lv.gate >= 0) cutCells(lv, new Set([...hard, lv.gate]), [lv.panel, lv.note], only); }
  let nb2 = 0;
  for (; ei < edges.length && nb2 < d.blink; ei++) { const t = edges[ei]; if (blocked.has(t) || used.has(t) || (loud.has(t) && only.has(t))) continue; lv.lasers.push({ i: t, m: 1 + (r() < 0.5 ? 1 : 0) }); used.add(t); nb2++; }
  // cameras on walls, looking along corridors
  // в 3D камера висит на стене комнаты под потолком и поворачивается между двумя проходами: 2 такта смотрит прямо
  // (в комнату и дальше, если проём напротив), 2 такта — в боковую дверь комнаты и дальше. В стену не смотрит.
  // v — её состояния по очереди: [откуда луч, направление, длина]
  const camC = shuffle(wallC.filter(t => lv.deco[t] == null));
  const rayOk = (from, k, len) => { let c = from; for (let s = 0; s < len; s++) { const cx2 = c % W + DX[k], cy2 = ((c / W) | 0) + DY[k]; if (cx2 < 0 || cy2 < 0 || cx2 >= W || cy2 >= H) break; c = id(cx2, cy2); if (!g[c]) break; if (dS[c] < 3 || c === lv.E) return false; } return true; };
  for (const t of camC) {
    if (lv.cams.length >= d.cams) break;
    const x = t % W, y = (t / W) | 0, opts = [];
    if (x % 2 === 0 && y % 2 === 0) continue;
    for (let k = 0; k < 4; k++) {
      const nx = x + DX[k], ny = y + DY[k]; if (nx < 0 || ny < 0 || nx >= W || ny >= H || !g[id(nx, ny)] || !rayOk(t, k, lv.camr)) continue;
      const R = id(nx, ny);
      for (const sd of [(k + 1) % 4, (k + 3) % 4]) { const n = stepT(lv, R, sd); if (n >= 0 && g[n] && rayOk(R, sd, lv.camr - 1)) opts.push([k, sd]); }
    }
    if (!opts.length || lv.cams.some(c => Math.abs(c.i % W - x) + Math.abs(((c.i / W) | 0) - y) < 4)) continue;
    // камера хоть раз видит путь вора, на сейф, дверь и щиток не смотрит. Путь видит поперёк: в каждом положении не больше 2 клеток пути —
    // вдоль пути (3–4 клетки за 2 свободных такта) не пройти, такие расстановки решатель почти всегда отсеивал
    const pick = easy ? opts : opts.filter(([k2, s2]) => { const a = ray(lv, t, k2, lv.camr), b = ray(lv, id(x + DX[k2], y + DY[k2]), s2, lv.camr - 1), na = a.filter(c => pathT.has(c)).length, nb = b.filter(c => pathT.has(c)).length; return na + nb > 0 && na <= 2 && nb <= 2 && !onSpot(new Set([...a, ...b])); });
    if (!pick.length) continue;
    const [k, sd] = pick[Math.floor(r() * pick.length)], R = id(x + DX[k], y + DY[k]);
    lv.cams.push({ i: t, k, s: sd, room: R, v: [[t, k, lv.camr], [R, sd, lv.camr - 1]] });
  }
  // щиток видеонаблюдения (с дела №11): одна камера неподвижна и смотрит прямо всегда, пока систему не взломают.
  // Неподвижной делаем ту, что смотрит на путь к добыче; щиток — в комнате, куда можно дойти мимо неё
  if (d.cctv && lv.cams.length) {
    const toGem = bfs(lv, lv.gem, null, true), onPath = new Set();
    for (let c = lv.S, n = 0; n < 400 && c !== lv.gem && toGem[c] > 0; n++) {
      onPath.add(c); let nx = -1;
      for (let k = 0; k < 4; k++) { const q = stepT(lv, c, k); if (q >= 0 && g[q] && toGem[q] === toGem[c] - 1) { nx = q; break; } }
      if (nx < 0) break; c = nx;
    }
    const ray0 = c => ray(lv, c.i, c.k, lv.camr), fx = lv.cams.find(c => ray0(c).some(q => onPath.has(q) && pathT.has(q))) || lv.cams.find(c => ray0(c).some(q => pathT.has(q))) || (easy ? lv.cams[0] : null);
    if (!fx) return null;
    fx.fix = 1; fx.v = [[fx.i, fx.k, lv.camr]];
    const blocked = new Set(ray(lv, fx.i, fx.k, lv.camr)); if (lv.gate >= 0) blocked.add(lv.gate);
    const reach = bfs(lv, lv.S, blocked, true), wch = watchedCells(lv), spec = [lv.S, lv.E, lv.gem, lv.door, lv.note, lv.gate, lv.panel], cand = [];
    for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (reach[t] >= 3 && !spec.includes(t) && !wch.has(t) && !lv.lasers.some(l => l.i === t)) cand.push(t); }
    if (!cand.length) return null;
    const dc = pref(cand.filter(t => dead.includes(t))), pool = dc.length ? dc : pref(cand);
    lv.cctv = pool[Math.floor(r() * pool.length)];
    special.add(lv.cctv);
  }
  // coffee stains: parts of the blueprint the navigator cannot read (never over hazards or key tiles)
  if (d.stains) {
    const haz = new Set(lv.lasers.map(l => l.i));
    for (const gd of lv.guards) { const P = gPeriod(gd); for (let t = 0; t < P; t++) { const q = guardAt(gd, t); haz.add(q.i); ray(lv, q.i, q.face, lv.vr).forEach(c => haz.add(c)); } }
    for (const c of lv.cams) { haz.add(c.i); for (const [a, k, n] of c.v) ray(lv, a, k, n).forEach(x => haz.add(x)); }
    for (let si = 0; si < d.stains; si++) for (let at = 0; at < 80; at++) {
      const sw = 3 + Math.floor(r() * 2), sh = 3 + Math.floor(r() * 2), x0 = 1 + Math.floor(r() * (W - sw - 1)), y0 = 1 + Math.floor(r() * (H - sh - 1));
      const cells = []; let ok = true;
      for (let y = y0; y < y0 + sh && ok; y++) for (let x = x0; x < x0 + sw; x++) { const t = id(x, y); if (special.has(t) || haz.has(t) || lv.stains.some(q => q.set.has(t))) { ok = false; break; } cells.push(t); }
      if (!ok || cells.filter(t => g[t]).length < 4) continue;
      lv.stains.push({ x0, y0, w: sw, h: sh, set: new Set(cells) }); break;
    }
    if (!easy && lv.stains.length < d.stains) return null;
  }
  if (seenBy(lv, 0, lv.S)) return null;
  // старт попытки: туда не смотрит никто ни в какой такт (такт начала у попытки свой)
  if (st && watchedCells(lv).has(lv.S)) return null;
  // the thief spends many ticks at the safe and at the door keypad: nobody may ever look there
  if (spotsWatched(lv)) return null;
  const sol = solve(lv); if (!sol || !solveRT(lv)) return null;
  if (!easy && sol.length > capOf(L)) return null;
  lv.best = sol.length; lv.sol = sol;
  const limitOf = n => limitFor(lv, n);
  lv.limit = limitOf(sol.length);
  lv.starts = [{ s: lv.S, f: lv.face0 || 0, best: sol.length, limit: lv.limit }];
  if (L > 0 && !st) {
    // other safe starting spots: every retry begins somewhere new, so the navigator has to find the thief again
    const danger = new Set([...special, ...lv.lasers.map(l => l.i)]);
    for (const gd of lv.guards) { const P = gPeriod(gd); for (let t = 0; t < P; t++) { const q = guardAt(gd, t); danger.add(q.i); ray(lv, q.i, q.face, lv.vr).forEach(c => danger.add(c)); } }
    for (const c of lv.cams) for (const [a, k, n] of c.v) ray(lv, a, k, n).forEach(x => danger.add(x));
    const dG = bfs(lv, lv.gem, null, true), cand = [];
    for (let cy = 0; cy < ch; cy++) for (let cx = 0; cx < cw; cx++) { const t = id(2 * cx + 1, 2 * cy + 1); if (!danger.has(t) && dG[t] >= 4) cand.push(t); }
    shuffle(cand);
    const cap = capOf(L);
    // до 8 мест старта (14.11, было 4): по кругу из 4 вор к пятой попытке знал их все
    for (let i = 0; i < cand.length && lv.starts.length < 8 && i < 40; i++) {
      const c = cand[i], f = Math.floor(r() * 4), x = c % W, y = (c / W) | 0;
      if (L >= 3 && Object.keys(lv.deco).some(k => Math.max(Math.abs(k % W - x), Math.abs(((k / W) | 0) - y)) <= 1)) continue;
      const s2 = solve(lv, { pos: c, face: f, t: 0, gem: false, note: lv.note < 0, open: lv.door < 0, gateOff: lv.gate < 0 });
      if (s2 && s2.length <= cap && solveRT(lv, { pos: c, t: 0, gem: false, note: lv.note < 0, open: lv.door < 0, gateOff: lv.gate < 0 })) lv.starts.push({ s: c, f, best: s2.length, limit: limitOf(s2.length) });
    }
  }
  return lv;
}
/* ---------- охрана: патруль туда-обратно, иногда заход в соседнюю комнату ---------- */
// период одного охранника: rep раз туда-обратно, потом заход из первой клетки маршрута в сторону и назад
function gPeriod(gd) { const Pb = 2 * (gd.path.length - 1); return gd.side ? gd.rep * Pb + 2 * gd.side.length : Pb; }
function guardAt(gd, t) {
  const p = gd.path, n = p.length, Pb = 2 * (n - 1);
  let tt = t;
  if (gd.side) {
    const Pg = gPeriod(gd), x = ((t % Pg) + Pg) % Pg, B = gd.rep * Pb;
    // end — заход с дальнего конца маршрута: круг патруля начинается с последней клетки
    const p0 = gd.end ? p[n - 1] : p[0];
    if (x >= B) {
      const sd = gd.side, trip = [p0, ...sd, ...sd.slice(0, -1).reverse()], j = x - B, nx = j + 1 < trip.length ? trip[j + 1] : p0;
      return { i: trip[j], face: dirOf(gd.W, trip[j], nx) };
    }
    tt = x + (gd.end ? n - 1 : 0);
  }
  const idx = ((tt % Pb) + Pb) % Pb;
  const i = idx < n ? idx : Pb - idx, fwd = idx < n - 1, j = fwd ? i + 1 : i - 1;
  return { i: p[i], face: dirOf(gd.W, p[i], p[j]) };
}
// заход: из первой клетки маршрута через проём в соседнюю комнату (2 или 4 клетки), только туда, где можно обойти
function addSideTrips(lv, dS, used, r) {
  if (lv.L < 3) return;
  const { W, H, g } = lv, special = new Set([lv.S, lv.E, lv.gem, lv.door, lv.note, lv.gate, lv.panel, lv.cctv].filter(x => x >= 0));
  for (const gd of lv.guards) {
    const ok = c => c >= 0 && g[c] && !used.has(c) && !special.has(c) && dS[c] >= 3 && !lv.lasers.some(l => l.i === c);
    const opts = [];
    for (const end of [0, 1]) for (let k = 0; k < 4; k++) {
      const p0 = end ? gd.path[gd.path.length - 1] : gd.path[0];
      const a = stepT(lv, p0, k), b = a >= 0 ? stepT(lv, a, k) : -1;
      if (!ok(a) || !ok(b) || gd.path.includes(a)) continue;
      const side = [a, b], c2 = stepT(lv, b, k), d2 = c2 >= 0 ? stepT(lv, c2, k) : -1;
      if (r() < 0.5 && ok(c2) && ok(d2)) side.push(c2, d2);
      side.end = end;
      opts.push(side);
    }
    const keyed = opts.map(o => [r(), o]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
    for (const side of keyed) {
      // как и маршрут, заход не должен перекрывать единственный путь
      const gb = new Set([...lv.lasers.filter(l => l.m === 0).map(l => l.i), ...lv.guards.flatMap(q => [...q.path, ...(q.side || [])]), ...side]);
      const ra = bfs(lv, lv.S, gb, true); if (ra[lv.gem] < 0 || ra[lv.E] < 0 || (lv.note >= 0 && ra[lv.note] < 0)) continue;
      if (lv.gate >= 0) { gb.add(lv.gate); const rb = bfs(lv, lv.S, gb, true); if (rb[lv.panel] < 0) continue; }
      gd.side = side.slice(); gd.end = side.end; gd.rep = 2 + Math.floor(r() * 2); side.forEach(c => used.add(c)); break;
    }
  }
}
// укрытия (шкаф или портьера у глухой стены) — в комнатах рядом с охраной; генерацию дела не меняют
function addHides(lv) {
  lv.hides = [];
  if (lv.L < 3 || !lv.guards.length) return;
  const r = RNG(lv.seed + '|hide|' + lv.L + (lv.att ? '|' + lv.att : '')), { W, H, g } = lv;
  const busy = new Set([lv.S, lv.E, lv.gem, lv.note, lv.panel, lv.cctv].filter(c => c >= 0));
  const gp = lv.guards.flatMap(gd => [...gd.path, ...(gd.side || [])]);
  const cand = [];
  for (let y = 1; y < H; y += 2) for (let x = 1; x < W; x += 2) {
    const c = y * W + x; if (!g[c] || busy.has(c)) continue;
    // не на стене с камерой: портьера там до потолка
    const walls = [0, 1, 2, 3].filter(d => { const t = stepT(lv, c, d); return t >= 0 && !g[t] && lv.deco[t] == null && !lv.cams.some(q => q.i === t); });
    const near = Math.min(...gp.map(q => Math.abs(q % W - x) + Math.abs(((q / W) | 0) - y)));
    if (walls.length && near <= 2) cand.push({ c, walls, near, k: r() });
  }
  cand.sort((a, b) => a.near - b.near || a.k - b.k);
  const want = lv.guards.length >= 2 ? 2 : 1;
  for (const h of cand) {
    if (lv.hides.length >= want) break;
    if (lv.hides.some(q => Math.abs(q.c % W - h.c % W) + Math.abs(((q.c / W) | 0) - ((h.c / W) | 0)) < 4)) continue;
    // к внутренней стене, если есть: на наружных в 3D окна (15.11)
    const out = d => { const t = stepT(lv, h.c, d), x = t % W, y = (t / W) | 0; return x === 0 || y === 0 || x === W - 1 || y === H - 1; }, inner = h.walls.filter(d => !out(d)), ws = inner.length ? inner : h.walls;
    lv.hides.push({ c: h.c, d: ws[Math.floor(r() * ws.length)], kind: r() < 0.5 ? 'wardrobe' : 'drape' });
  }
}
/* ---------- шум: обычные шаги слышно на HEAR клеток по проходам (крадётся — тихо); охранник идёт туда, стоит HOLD тактов и возвращается ---------- */
export const HEAR = 4, HOLD = 2;
// где охранник k в такт t с учётом тревог по шуму (s.det[k] — список заходов на шум)
export function guardPos(lv, s, k, t) {
  const gd = lv.guards[k], dl = s && s.det && s.det[k];
  let off = 0;
  if (dl) for (const d of dl) {
    if (t <= d.t0) break;
    if (t <= d.t0 + d.seq.length) return d.seq[t - d.t0 - 1];
    off += d.seq.length;
  }
  return guardAt(gd, t - off);
}
const onAlert = (s, k) => { const dl = s.det && s.det[k], d = dl && dl[dl.length - 1]; return !!d && s.t < d.t0 + d.seq.length; };
function hearNoise(lv, s, c) {
  const dist = bfs(lv, c, null, s.open);
  for (let k = 0; k < lv.guards.length; k++) {
    if (onAlert(s, k)) continue;
    const g0 = guardPos(lv, s, k, s.t).i;
    if (!(dist[g0] > 0 && dist[g0] <= HEAR)) continue;
    // путь к шуму: по убыванию расстояния до места шума
    const out = []; let cc = g0;
    while (cc !== c) { let nx = -1; for (let q = 0; q < 4; q++) { const n = stepT(lv, cc, q); if (n >= 0 && dist[n] === dist[cc] - 1) { nx = n; break; } } if (nx < 0) break; out.push(nx); cc = nx; }
    if (cc !== c) continue;
    const seq = [], cells = [g0, ...out];
    for (let i = 1; i < cells.length; i++) seq.push({ i: cells[i], face: dirOf(lv.W, cells[i - 1], cells[i]) });
    const f = seq[seq.length - 1].face;
    for (let h = 0; h < HOLD; h++) seq.push({ i: c, face: h % 2 ? (f + 2) % 4 : f });
    for (let i = cells.length - 2; i >= 0; i--) seq.push({ i: cells[i], face: dirOf(lv.W, cells[i + 1], cells[i]) });
    s.det = Object.assign({}, s.det, { [k]: [...((s.det && s.det[k]) || []), { t0: s.t, seq }] });
    s.heard = (s.heard || 0) + 1;
  }
}
let curW = 0;
function dirOf(W, a, b) { const ax = a % W, ay = (a / W) | 0, bx = b % W, by = (b / W) | 0; return bx > ax ? 1 : bx < ax ? 3 : by > ay ? 2 : 0; }
// камера: состояние в такт t (0 — прямо, 1 — в боковую дверь; у неподвижной одно) и клетки под взглядом.
// После взлома щитка видеонаблюдения (s.camOff) камеры не видят ничего
const camState = (c, t) => Math.floor(t / 2) % c.v.length;
function camCells(lv, c, t, s) { if (s && s.camOff) return []; const [a, k, n] = c.v[camState(c, t)]; return ray(lv, a, k, n); }
const laserOn = (l, t) => l.m === 0 || (l.m === 1 ? t % 2 === 0 : t % 2 === 1);
function stepT(lv, c, k) { const x = c % lv.W + DX[k], y = ((c / lv.W) | 0) + DY[k]; if (x < 0 || y < 0 || x >= lv.W || y >= lv.H) return -1; return y * lv.W + x; }
function ray(lv, from, k, len) { const out = []; let c = from; for (let s = 0; s < len; s++) { c = stepT(lv, c, k); if (c < 0 || !lv.g[c] || c === lv.door) break; out.push(c); } return out; }
function seenBy(lv, t, x, s) {
  curW = lv.W;
  const hid = !!(s && s.hidden);
  if (!hid) for (let k = 0; k < lv.guards.length; k++) { const { i, face } = guardPos(lv, s, k, t); if (i === x || ray(lv, i, face, lv.vr || VR).includes(x)) return 'guard'; }
  if (!hid) for (const c of lv.cams) if (camCells(lv, c, t, s).includes(x)) return 'cam';
  for (const l of lv.lasers) if (l.i === x && laserOn(l, t)) return 'laser';
  return '';
}
function whoCaught(lv, s) {
  curW = lv.W;
  for (let k = 0; k < lv.guards.length; k++) { const { i, face } = guardPos(lv, s, k, s.t); if (i === s.pos || ray(lv, i, face, lv.vr || VR).includes(s.pos)) return k; }
  for (let k = 0; k < lv.guards.length; k++) { if (s.trail.length > 1 && guardPos(lv, s, k, s.t - 1).i === s.pos) return k; }
  return -1;
}
function caughtCheck(lv, prev, cur, t, s) {
  const r = seenBy(lv, t, cur, s); if (r) return r;
  curW = lv.W;
  if (t > 0 && !(s && s.hidden)) for (let k = 0; k < lv.guards.length; k++) { if (guardPos(lv, s, k, t - 1).i === cur && guardPos(lv, s, k, t).i === prev) return 'guard'; }
  return '';
}
const gcd = (a, b) => b ? gcd(b, a % b) : a, lcm = (a, b) => a / gcd(a, b) * b;
function codeFor(seed, L, att) { return doorFor(seed, L, att).code; }

/* ---------- проверка мест, где вор долго стоит ---------- */
function watchedCells(lv) {
  const out = new Set(), P = period(lv);
  for (let t = 0; t < P; t++) {
    for (const gd of lv.guards) { const q = guardAt(gd, t); out.add(q.i); ray(lv, q.i, q.face, lv.vr).forEach(c => out.add(c)); }
    for (const c of lv.cams) camCells(lv, c, t).forEach(x => out.add(x));
  }
  return out;
}
function spotsWatched(lv) {
  if (!lv.guards.length && !lv.cams.length) return false;
  const w = watchedCells(lv), spots = [];
  if (lv.safe) spots.push(lv.gem);
  if (lv.door >= 0) spots.push(lv.door + (lv.door - lv.gem));   // клетка перед дверью, где вор набирает код
  if (lv.panel >= 0) spots.push(lv.panel);
  if (lv.cctv >= 0) spots.push(lv.cctv);   // у щитка видеонаблюдения вор ждёт, пока штурман вводит пароль
  return spots.some(c => w.has(c));
}

/* ---------- решатели под 3D-правила: поворот ничего не стоит ---------- */
function period(lv) {
  let P = 2;
  for (const gd of lv.guards) P = lcm(P, gPeriod(gd));
  for (const c of lv.cams) P = lcm(P, 2 * c.v.length);
  return P;
}
// кто видит клетку в такт t (охрана с лучом, камеры, лазеры; без шума и укрытий) — таблица на весь период.
// Решатели берут ответ из неё, а не считают лучи на каждом шаге: на больших делах это в десятки раз быстрее
function dangerOf(lv, P) {
  if (lv._dt && lv._dt.P === P) return lv._dt;
  const N = lv.W * lv.H, nG = lv.guards.length, D = new Uint8Array(P * N), gp = new Int32Array(P * nG), C = lv.cctv >= 0 ? new Uint8Array(P * N) : null;
  for (let t = 0; t < P; t++) {
    const o = t * N;
    lv.guards.forEach((gd, k) => { const { i, face } = guardAt(gd, t); gp[t * nG + k] = i; D[o + i] = 1; for (const c of ray(lv, i, face, lv.vr || VR)) D[o + c] = 1; });
    for (const c of lv.cams) for (const x of camCells(lv, c, t)) (C || D)[o + x] = 1;   // C — камеры, которые выключит взлом
    for (const l of lv.lasers) if (laserOn(l, t)) D[o + l.i] = 1;
  }
  Object.defineProperty(lv, '_dt', { value: { P, N, nG, D, gp, C }, configurable: true, writable: true });
  return lv._dt;
}
// то же, что caughtCheck(lv, prev, cur, t) без шума: виден в такт t или поменялся клетками с охранником; f & 8 — камеры выключены
function caughtFast(T, prev, cur, t, f) {
  const a = t % T.P; if (T.D[a * T.N + cur] || (T.C && !(f & 8) && T.C[a * T.N + cur])) return true;
  if (t > 0) { const b = (t - 1) % T.P; for (let k = 0; k < T.nG; k++) if (T.gp[b * T.nG + k] === cur && T.gp[a * T.nG + k] === prev) return true; }
  return false;
}
const flags0 = (lv, from) => (from ? ((from.gem ? 1 : 0) | (from.note || from.open ? 2 : 0) | (from.gateOff ? 4 : 0) | (from.camOff ? 8 : 0)) : 0) | (lv.gate < 0 ? 4 : 0) | (lv.note < 0 ? 2 : 0);
const stepOk = (lv, c, f) => c >= 0 && !!lv.g[c] && !(c === lv.door && !(f & 2)) && !(c === lv.gate && !(f & 4));
const nextF = (lv, c, f) => f | (c === lv.gem ? 1 : 0) | (c === lv.note ? 2 : 0) | (c === lv.panel ? 4 : 0) | (c === lv.cctv ? 8 : 0);   // 8 — камеры взломаны (вор у щитка, штурман ввёл пароль)

// Пошаговый режим («Вором вслепую»): каждый переход в клетку и каждое «ждать» — один такт, проверка после шага, как в 2D.
// Возвращает путь (клетка на каждый такт) или null.
// буферы решателей: состояние (клетка, такт периода, флаги) — номер в плоском массиве, а не ключ в Map
const MAX_STATES = 4e6;
let PAR = new Int32Array(0), QUE = new Int32Array(0), SEEN = new Uint8Array(0), RS = new Int32Array(0), rsStamp = 0;
export function solve(lv, from) {
  // флаги: 1 добыча, 2 записка/дверь, 4 барьер выкл, 8 камеры выкл (этот бит — только на делах со щитком видеонаблюдения)
  const FB = lv.cctv >= 0 ? 4 : 3, FM = (1 << FB) - 1, P = period(lv), key = (p, t, f) => ((p * P + t) << FB) | f, T = dangerOf(lv, P), S = T.N * P * (1 << FB);
  if (S > MAX_STATES) return null;   // период охраны слишком длинный: такое дело генератор не берёт
  if (PAR.length < S) { PAR = new Int32Array(S); QUE = new Int32Array(Math.min(S, 900005)); }
  PAR.fill(-1, 0, S);
  const p0 = from ? from.pos : lv.S, t0 = from ? from.t % P : 0, f0 = flags0(lv, from), k0 = key(p0, t0, f0);
  PAR[k0] = -2; QUE[0] = k0;
  let tail = 1;
  for (let h = 0; h < tail; h++) {
    const k = QUE[h], f = k & FM, pt = k >> FB, p = (pt / P) | 0, t = pt - p * P;
    if (p === lv.E && (f & 1)) {
      const path = []; for (let c = k; PAR[c] >= 0; c = PAR[c]) path.push(((c >> FB) / P) | 0);
      return path.reverse();
    }
    for (let d = -1; d < 4; d++) {
      const np = d < 0 ? p : stepT(lv, p, d);
      if (d >= 0 && !stepOk(lv, np, f)) continue;
      const nt = t + 1;
      if (caughtFast(T, p, np, nt, f)) continue;
      const kk = key(np, nt % P, nextF(lv, np, f));
      if (PAR[kk] !== -1) continue;
      PAR[kk] = k; QUE[tail++] = kk;
    }
    if (tail > 900000) return null;
  }
  return null;
}

// Живой режим: внутри такта вор успевает пройти до RT_STEPS клеток (комната → проём → комната),
// каждая клетка проверяется по положению охраны в этом такте; на смене такта проверяется клетка, где он стоит.
// Возвращает число тактов до выхода или 0.
export const RT_STEPS = 2;
export function solveRT(lv, from) {
  const FB = lv.cctv >= 0 ? 4 : 3, FS = 1 << FB, P = period(lv), key = (p, t, f) => ((p * P + t) << FB) | f, T = dangerOf(lv, P), N = T.N, S = N * P * FS,
    seenT = (t, c, f) => T.D[(t % P) * N + c] || (T.C && !(f & 8) && T.C[(t % P) * N + c]);
  if (S > MAX_STATES) return 0;
  if (SEEN.length < S) SEEN = new Uint8Array(S);
  SEEN.fill(0, 0, S);
  if (RS.length < N * 16) { RS = new Int32Array(N * 16); rsStamp = 0; }
  const p0 = from ? from.pos : lv.S, t0 = from ? from.t % P : 0, f0 = flags0(lv, from);
  if (!T.noisy) T.noisy = noisyCells(lv, P);
  const noisy = T.noisy;
  SEEN[key(p0, t0, f0)] = 1;
  let layer = [[p0, t0, f0]], seenN = 1;
  for (let ticks = 0; layer.length && ticks < 2000; ticks++) {
    const next = [];
    for (const [p, t, f] of layer) {
      // все клетки, куда можно дойти за этот такт
      const reach = [[p, f]], st = ++rsStamp;   // RS[клетка*8+флаги] === st — уже дошли в этом такте
      RS[p * FS + f] = st;
      for (let s = 0, from0 = 0; s < RT_STEPS; s++) {
        const to = reach.length;
        for (let i = from0; i < to; i++) {
          const [c, cf] = reach[i];
          for (let d = 0; d < 4; d++) {
            const n = stepT(lv, c, d); if (!stepOk(lv, n, cf) || seenT(t, n, cf)) continue;
            // второй шаг за такт — это обычная ходьба, она слышна: нельзя, если первая или вторая клетка в зоне слышимости (там вор крадётся)
            if (s > 0 && (noisy[(t % P) * N + c] || noisy[(t % P) * N + n])) continue;
            const nf = nextF(lv, n, cf);
            if (n === lv.E && (nf & 1)) return ticks + 1;
            if (RS[n * FS + nf] === st) continue;
            RS[n * FS + nf] = st; reach.push([n, nf]);
          }
        }
        from0 = to;
      }
      for (const [c, cf] of reach) {
        const nt = (t + 1) % P;
        if (seenT(t + 1, c, cf)) continue;
        const kk = key(c, nt, cf); if (SEEN[kk]) continue;
        SEEN[kk] = 1; seenN++; next.push([c, nt, cf]);
      }
    }
    if (seenN > 900000) return 0;
    layer = next;
  }
  return 0;
}

// клетки, где охрана услышит обычные шаги: noisy[t * N + c] по такту периода; дверь считаем открытой — так строже
function noisyCells(lv, P) {
  const memo = new Map(), N = lv.W * lv.H, out = new Uint8Array(P * N);
  for (let t = 0; t < P; t++) {
    for (const gd of lv.guards) {
      const q = guardAt(gd, t).i;
      if (!memo.has(q)) memo.set(q, bfs(lv, q, null, true));
      const d = memo.get(q); for (let c = 0; c < d.length; c++) if (d[c] >= 0 && d[c] <= HEAR) out[t * N + c] = 1;
    }
  }
  return out;
}

/* ---------- одна попытка дела — это список событий ----------
   g      брифинг закрыт, пошёл таймер
   T<n>   наступил такт n (живой режим, n в base36)
   m<c>   вор перешёл в клетку c (живой режим, base36); r<c> — то же обычным шагом: охрана рядом слышит (m — крадётся, тихо)
   h / u  спрятался в укрытие / вышел из него
   M<c>   шаг в клетку c за один такт (режим «Вором вслепую»)
   w      ждать один такт (режим «Вором вслепую»)
   k<i>   кнопка сейфа, c<i> провод щитка, o/x<rid> верный/неверный код двери, z время вышло
   j      вор подключился к щитку видеонаблюдения; v / y — штурман ввёл верный / неверный пароль (камеры выкл / ошибка) */
export const EV_RE = /^(g|z|w|n|h|u|j|v|y|T[0-9a-z]{1,5}|[mMr][0-9a-z]{1,4}|k[0-5]|c[0-5]|[ox][a-z0-9]{3,8})$/;
// старт попытки (14.11): место — из lv.starts вразнобой (одно место два раза подряд не выпадает), а такт начала t —
// свой у каждой попытки: охрана, камеры и мигающие лазеры каждый раз в другой фазе, заученное «когда идти» не работает.
// Такт берём, только если с ним дело решается обоими решателями; не нашли — такт 0 (с ним этот старт проверен при генерации).
// Первая попытка — как раньше: старт S, такт 0. Всё из кода, дела и номера попытки — у вора и штурмана одинаково
// место из n по номеру попытки: перестановка на каждые n попыток, на стыке перестановок одно место два раза подряд не выпадает
function placeOf(key, n, att) {
  if (n < 3) return att % n;
  const perm = b => { const r = RNG(key + '@' + b), a = []; for (let i = 0; i < n; i++) a.push(i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const b = Math.floor((att - 1) / n), a = perm(b), prev = b ? perm(b - 1)[n - 1] : 0;
  if (a[0] === prev) [a[0], a[1]] = [a[1], a[0]];
  return a[(att - 1) % n];
}
function startPlace(lv, att) { return placeOf(lv.seed + '@' + lv.L, lv.starts.length, att); }
export function startOf(lv, att) {
  att = att | 0;
  const st = lv.starts || [{ s: lv.S, f: lv.face0 || 0, best: lv.best, limit: lv.limit }];
  if (!att || lv.L === 0) return Object.assign({ t: 0 }, st[0]);
  if (!lv._att) Object.defineProperty(lv, '_att', { value: new Map() });
  if (lv._att.has(att)) return lv._att.get(att);
  const base = st[startPlace(lv, att)], P = period(lv), r = RNG(lv.seed + '@t' + lv.L + '@' + att);
  const from = t => ({ pos: base.s, t, gem: false, note: lv.note < 0, open: lv.door < 0, gateOff: lv.gate < 0 });
  let out = Object.assign({ t: 0 }, base);
  for (let k = 0; k < 12; k++) {
    const t = 1 + Math.floor(r() * (P - 1)), p = solve(lv, from(t));
    if (p && p.length <= capOf(lv.L) && solveRT(lv, from(t))) { out = { s: base.s, f: base.f, t, best: p.length, limit: limitFor(lv, p.length) }; break; }
  }
  lv._att.set(att, out);
  return out;
}
export function newSim(lv, att) { const st = startOf(lv, att); return { pos: st.s, face: st.f, t: st.t, ph: st.t, gem: false, note: lv.note < 0, open: lv.door < 0, gateOff: !(lv.gate >= 0), pstrikes: 0, pcut: 0, plugged: false, camOff: false, hstrikes: 0, caught: '', won: false, trail: [st.s], wrong: 0, steps: 0, sp: 0, strikes: 0 }; }
export function cloneSim(s) { return Object.assign({}, s, { trail: s.trail.slice() }); }
export const adjCell = (lv, a, b) => Math.abs(a % lv.W - b % lv.W) + Math.abs(((a / lv.W) | 0) - ((b / lv.W) | 0)) === 1;
// cur = { safe, panel } — данные сейфа и щитка текущей попытки
export function applyEv(lv, s, e, cur) {
  if (s.caught || s.won || !EV_RE.test(e)) return false;
  if (e === 'g') { if (s.go) return false; s.go = true; return true; }
  if (e === 'z') { s.caught = 'time'; return true; }
  // n — вор взял записку со стола (в 3D: E, посмотрел, убрал в инвентарь)
  if (e === 'n') { if (s.noteTaken || lv.note < 0 || s.pos !== lv.note) return false; s.noteTaken = true; return true; }
  if (e === 'h') { if (s.hidden || !(lv.hides || []).some(h => h.c === s.pos)) return false; s.hidden = true; return true; }
  if (e === 'u') { if (!s.hidden) return false; s.hidden = false; const why = seenBy(lv, s.t, s.pos, s); if (why) s.caught = why; return true; }
  if (e[0] === 'o') { if (s.open) return false; s.open = true; return true; }
  if (e[0] === 'x') { s.wrong++; return true; }
  if (e[0] === 'k') {
    const sf = cur && cur.safe;
    if (!lv.safe || !sf || s.pos !== lv.gem || s.gem) return false;
    if (+e[1] === sf.order[s.sp]) { s.sp++; if (s.sp >= 4) s.gem = true; }
    else { s.strikes++; if (s.strikes >= sf.maxStrikes) s.caught = 'safe'; }
    return true;
  }
  if (e[0] === 'c') {
    const pn = cur && cur.panel;
    if (!(lv.panel >= 0) || !pn || s.pos !== lv.panel || s.gateOff) return false;
    if (+e[1] === pn.cuts[s.pcut | 0]) { s.pcut = (s.pcut | 0) + 1; if (s.pcut >= pn.rounds) s.gateOff = true; }
    else { s.pstrikes++; if (s.pstrikes >= pn.maxStrikes) s.caught = 'panel'; }
    return true;
  }
  // щиток видеонаблюдения: подключиться можно, только стоя у него; пароль проверяет компьютер вора
  if (e === 'j') { if (!(lv.cctv >= 0) || s.pos !== lv.cctv || s.plugged) return false; s.plugged = true; return true; }
  if (e === 'v') { if (!s.plugged || s.camOff) return false; s.camOff = true; return true; }
  if (e === 'y') { if (!s.plugged || s.camOff) return false; s.hstrikes = (s.hstrikes | 0) + 1; if (s.hstrikes >= 2) s.caught = 'cctv'; return true; }
  if (e[0] === 'T') {
    const n = parseInt(e.slice(1), 36); if (!(n > s.t)) return false;
    while (s.t < n) { s.t++; const why = seenBy(lv, s.t, s.pos, s); if (why) { s.caught = why; break; } }
    return true;
  }
  if (e === 'w') { s.t++; const why = caughtCheck(lv, s.pos, s.pos, s.t, s); if (why) s.caught = why; return true; }
  const c = parseInt(e.slice(1), 36);
  if (s.hidden || !adjCell(lv, s.pos, c) || !lv.g[c] || (c === lv.door && !s.open)) return false;
  const pv = s.pos; s.pos = c; s.steps++; s.trail.push(c);
  if (e[0] === 'M') s.t++;
  if (c === lv.note) s.note = true;
  if (c === lv.gem && !lv.safe) s.gem = true;
  if (c === lv.gate && !s.gateOff) { s.caught = 'gate'; return true; }
  const why = e[0] === 'M' ? caughtCheck(lv, pv, c, s.t, s) : seenBy(lv, s.t, c, s);
  if (why) { s.caught = why; return true; }
  if (e[0] === 'r') hearNoise(lv, s, c);
  if (c === lv.E && s.gem) s.won = true;
  return true;
}
export function simulate(lv, log, att, cur) { const s = newSim(lv, att); for (const e of log) applyEv(lv, s, e, cur); return s; }

export { levelFor, gPeriod, period, LAMPS, SAFE_ORDERS, SERIES, wireRuleText, wireCut, cctvRuleText, DX, DY, VR, CAM_R, PLACES, GLYPHS, DCOL, SHAPES, ARW, ARWN, REL, RELA, WCOL, hashStr, RNG, safeFor, doorFor, doorTypeOf, panelFor, cctvFor, CCTV_MODELS, diff, getLevel, bfs, guardAt, dirOf, camState, camCells, laserOn, stepT, ray, seenBy, whoCaught, caughtCheck, codeFor, watchedCells };
