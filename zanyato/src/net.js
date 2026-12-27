// Онлайн: комната по коду через Supabase Realtime (каналы broadcast и presence, без таблиц) — тот же проект, что у «Реактора».
// Кто сейчас бегает, у того телефон и решает: попал пылесос или нет, открыта ли дверь. Поэтому прыжок всегда честный, даже если сеть тормозит.
// Пылесосом управляет сидящий, его движение приходит по сети и дорисовывается вперёд на задержку.
import { newMatch, step, setPhase, seat, stepRunner, collide, fall, use, emit, apples, R, MODES } from './sim.js';
import { LOOK } from './look.js';
import { clean, or, who } from './names.js';
import { MAP } from './map.js';
const URL_ = 'https://ulfqprrjdyycznobirxw.supabase.co';
const PUB = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InVsZnFwcnJqZHl5Y3pub2Jpcnh3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTM3OTg4NTMsImV4cCI6MjEwOTM3NDg1M30.zIjRlMNnqg59jZRprHcCoIkoBiIis45vw5vP4bhF_tc'; // публичный ключ (anon), такой же лежит в остальных играх
const LIB = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js';
const V = 2, HZ = 10, FAST = .045, $ = s => document.querySelector(s), r2 = v => Math.round(v * 100) / 100, hyp = Math.hypot, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', CYR = { 'А': 'A', 'В': 'B', 'Е': 'E', 'К': 'K', 'М': 'M', 'Н': 'H', 'О': 'O', 'Р': 'P', 'С': 'C', 'Т': 'T', 'У': 'Y', 'Х': 'X' };
const rnd = n => { const b = new Uint8Array(n); try { crypto.getRandomValues(b); } catch (e) { for (let i = 0; i < n; i++) b[i] = Math.random() * 256; } let s = ''; for (const x of b) s += ABC[x % ABC.length]; return s; };
const norm = s => String(s || '').toUpperCase().replace(/[А-ЯЁ]/g, c => CYR[c] || '').replace(/[^A-Z0-9]/g, '').slice(0, 4);
export const inClaude = () => !window.HUB && (typeof window.claude !== 'undefined' || /(^|\.)claude(usercontent)?\.(ai|com)$/i.test(location.hostname)); // адрес сайта samoclaude.github.io сюда не попадает
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
const now = () => performance.now(), CALM = ['land', 'turn', 'clink', 'charge', 'full', 'wall', 'up', 'botup', 'item', 'listen', 'thud'];

export class Net {
  constructor(G, S) { this.G = G; this.S = S; this.reset(); let id = null; try { id = localStorage.getItem('zanyato1:id'); if (!id) { id = rnd(10); localStorage.setItem('zanyato1:id', id); } } catch (e) {} this.id = (id || rnd(10)) + (new URLSearchParams(location.search).get('w') || '').slice(0, 2); /* ?w=2 — второе окно в том же браузере */ try { this.tab = new BroadcastChannel('zanyato-tab'); this.tab.onmessage = e => { if (e.data === this.id && this.on) { this.leave(); this.G.toMenu(); } }; } catch (e) {} }
  reset() { this.on = false; this.code = null; this.room = null; this.ch = null; this.st = 'off'; this.err = ''; this.host = false; this.peer = null; this.seen = 0; this.rtt = 160; this.off = null; this.best = 1e9; this.n = 0; this.again = false; this.mine = false; this.playing = false; this.stall = false; this.loading = this.want = this.ld = null; this.got = this.have = false; clearInterval(this.tm); this.clearLink(); }
  clearLink() { this.q = 0; this.evId = 0; this.evOut = []; this.evIn = 0; this.un = 0; this.unIn = 0; this.bsIn = 0; this.rem = null; this.reach = [0, 0]; this.lastQ = -1; this.inb = []; this.mq = []; this.gap = 9; this.hot = false; this.sv = null; this.dp = 0; this.hitT = 0; }
  fromLink() { if (inClaude()) return false; let h = location.hash.slice(1); try { h = decodeURIComponent(h); } catch (e) {} const c = norm(h); this.link = c.length === 4 ? c : null; return !!this.link; }

  /* ---------- экраны ---------- */
  screen(...k) { const m = $('#menu'); m.hidden = false; m.className = 'solid'; m.textContent = ''; const n = el('div', 'net'); n.append(...k); m.append(n); m.scrollTop = 0; return n; }
  btn(t, sub, c, f) { const b = el('button', 'cta ' + (c || ''), t); if (sub) b.append(el('small', '', sub)); b.addEventListener('click', () => { this.G.snd.unlock(); f(b); }); return b; }
  open() {
    if (inClaude()) { const a = el('a', 'cta', 'Открыть на сайте'); a.href = 'https://samoclaude.github.io/reactor/zanyato/'; a.target = '_blank'; a.rel = 'noopener'; a.append(el('small', '', 'samoclaude.github.io/reactor/zanyato')); this.screen(el('h1', '', 'Онлайн'), el('p', '', 'Здесь, внутри Claude, связь между телефонами закрыта. С двух телефонов играйте на сайте: там же записываются свои голоса.'), a, this.btn('Назад', '', 'alt', () => this.G.home())); return; }
    const S = this.S, link = this.link; if (link && clean(S.name)) { this.link = null; this.join(link); return; }
    if (link) { // пришёл по ссылке первый раз: спросить только имя
      const enter = () => { if (!W.ok()) return; this.link = null; this.G.full(); this.join(link); }, W = who(S, this.G.pics, () => this.save(), { nohero: true, enter }); this.screen(el('h1', '', 'Тебя зовут играть'), W.box, this.btn('Войти в комнату', link, '', enter), this.btn('Назад', '', 'off', () => { this.link = null; try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} this.G.home(); })); return;
    }
    const W = who(S, this.G.pics, () => this.save());
    const inp = el('input'); inp.id = 'joinCode'; inp.placeholder = 'КОД'; inp.maxLength = 6; inp.autocomplete = 'off'; inp.setAttribute('aria-label', 'Код комнаты'); const go = () => { const c = norm(inp.value); if (c.length === 4) { if (!W.ok()) return; this.G.full(); this.join(c); } else inp.focus(); }; inp.addEventListener('keydown', e => { if (e.key === 'Enter') go(); });
    this.screen(el('h1', '', 'Онлайн'), W.box, this.btn('Создать комнату', 'и отправить ссылку', '', () => { if (W.ok()) this.create(); }), el('p', '', 'или войди по коду'), inp, this.btn('Войти', '', 'alt', go), this.btn('Назад', '', 'off', () => this.G.home())).classList.add('two');
  }
  save() { try { localStorage.setItem('zanyato1', JSON.stringify(this.S)); } catch (e) {} }
  url() { return location.origin + location.pathname + '#' + this.code; }
  lobby() {
    if (!this.on || this.playing) return; const both = this.room && this.room.seats.every(Boolean); const t = this.err || (this.st === 'connecting' ? 'Подключаюсь…' : this.st === 'lost' ? 'Связь пропала, подключаюсь снова…' : !this.room ? 'Ищу комнату…' : both ? (this.loading ? `Загружаю карту: ${LOOK[this.loading].name.toLowerCase()}…` : `${or(this.room.names[1 - this.me()], 1 - this.me())} уже здесь, начинаем!`) : 'Ждём второго игрока. Отправь ему ссылку или продиктуй код.');
    const k = [el('h1', '', 'Комната'), el('div', 'code', this.code), el('p', '', t)]; if (this.room && !this.err) k.push(el('p', 'mdesc', `${this.room.map === 'cup' ? 'Турнир: каждый раз новая карта, до трёх побед' : LOOK[this.room.map].name}, режим «${this.room.rule === 'any' ? 'Сюрприз' : MODES[this.room.rule].name}»`)); if (this.host && !both && !this.err) k.push(this.btn(navigator.share ? 'Отправить ссылку' : 'Скопировать ссылку', '', '', b => this.share(b))); k.push(this.btn('Выйти', '', 'off', () => { this.leave(); this.G.home(); })); this.screen(...k);
  }
  async share(b) { const url = this.url(); if (navigator.share) { try { await navigator.share({ title: 'Занято!', text: `Заходи, кто дольше просидит? Код ${this.code}`, url }); return; } catch (e) { if (e && e.name === 'AbortError') return; } } try { await navigator.clipboard.writeText(url); b.textContent = 'Ссылка скопирована'; } catch (e) { b.textContent = url; b.style.userSelect = 'text'; } }

  /* ---------- связь ---------- */
  create() { this.G.full(); this.reset(); const me = this.S.me; this.host = true; this.on = true; this.code = rnd(4); const seats = [null, null], names = ['', '']; seats[me] = this.id; names[me] = or(this.S.name, me); this.room = { seats, host: this.id, names, target: this.S.target, map: this.S.map, rule: this.S.rule, n: 0 }; this.G.cup = null; this.connect(); }
  join(c) { this.reset(); this.on = true; this.code = c; this.connect(); }
  async connect() {
    this.st = 'connecting'; try { history.replaceState(null, '', '#' + this.code); } catch (e) {} if (this.tab) this.tab.postMessage(this.id); this.lobby();
    try { if (!window.supabase) await new Promise((y, n) => { const s = document.createElement('script'); s.src = LIB; s.onload = y; s.onerror = () => n(new Error('lib')); document.head.append(s); }); } catch (e) { this.err = 'Не загрузился модуль связи. Проверь интернет.'; this.lobby(); return; } if (!this.on) return;
    this.sb = this.sb || window.supabase.createClient(URL_, PUB, { auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false }, realtime: { params: { eventsPerSecond: 40 } } });
    const ch = this.sb.channel('zanyato-' + this.code, { config: { broadcast: { self: false, ack: false }, presence: { key: this.id } } }); this.ch = ch; ch.on('broadcast', { event: 'm' }, m => { if (this.ch === ch) this.hear((m && m.payload) || {}); }); ch.on('presence', { event: 'sync' }, () => {});
    ch.subscribe(s => { if (this.ch !== ch) return; if (s === 'SUBSCRIBED') { this.st = 'ok'; this.err = ''; try { ch.track({ on: 1 }); } catch (e) {} this.hello(); } else if (s === 'CHANNEL_ERROR' || s === 'TIMED_OUT' || s === 'CLOSED') this.st = 'lost'; this.lobby(); });
    this.t0 = now(); clearInterval(this.tm); this.tm = setInterval(() => this.beat(), 1000);
  }
  leave() { const ch = this.ch; this.voiced = null; if (this.on && this.G.vox) this.G.vox.all(); if (this.on) this.send('bye'); this.reset(); if (ch) { try { this.sb.removeChannel(ch); } catch (e) {} } const o = $('#stall'); if (o) o.remove(); if (!inClaude()) try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} }
  send(t, d) { if (!this.ch) return; try { const p = this.ch.send({ type: 'broadcast', event: 'm', payload: { t, f: this.id, ...d } }); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
  hello() { this.send('hello', { v: V, name: clean(this.S.name), me: this.S.me, n: this.n }); }
  beat() {
    if (!this.on) return; this.send('ping', { a: now() }); if (this.want) this.send('load', this.want); if (!this.room || !this.room.seats.every(Boolean)) { this.hello(); if (!this.host && !this.err && now() - this.t0 > 9000) { this.err = 'Комната не найдена. Возможно, хозяин вышел. Попроси новый код.'; this.lobby(); } if (this.st === 'connecting' && now() - this.t0 > 12000) { this.err = 'Не получается подключиться. Проверь интернет.'; this.lobby(); } }
  }
  hear(m) {
    if (!m.t || m.f === this.id) return; if (this.room && this.room.seats.includes(m.f)) { this.seen = now(); this.peer = m.f; }
    switch (m.t) {
      case 'ping': this.send('pong', { a: m.a, b: now(), to: m.f }); break;
      case 'pong': { if (m.to !== this.id) break; const r = now() - m.a; if (r < this.best * 1.25 || r < this.rtt * 1.1) { this.best = Math.min(this.best * 1.02, r); this.off = m.b - (m.a + now()) / 2; } this.rtt += (r - this.rtt) * .3; break; }
      case 'hello': if (!this.room || !(this.host || (this.playing && this.room.seats.includes(m.f)))) break; { const R_ = this.room; if (m.v !== V) { this.send('no', { to: m.f, why: 'Разные версии игры. Обновите страницу оба.' }); break; } let k = R_.seats.indexOf(m.f); if (k < 0) { k = R_.seats.indexOf(null); if (k < 0) { if (this.peer && now() - this.seen > 15000) k = R_.seats.indexOf(this.peer); else { this.send('no', { to: m.f, why: 'В комнате уже двое.' }); break; } } R_.seats[k] = m.f; R_.names[k] = or(m.name, k); this.peer = m.f; this.seen = now(); } this.send('room', { room: R_, to: m.f, w: this.playing ? this.full() : null }); if (this.playing) { this.voiced = null; this.shareVoice(); } if (this.host && !this.playing && R_.seats.every(Boolean)) { this.lobby(); clearTimeout(this.go); this.go = setTimeout(() => { if (this.on && !this.playing) this.launch(); }, 900); } } break;
      case 'room': if (m.to !== this.id || (this.host && this.room)) break; this.room = m.room; this.host = m.room.host === this.id; this.err = ''; this.peer = m.f; this.seen = now(); if (m.w && !this.playing) { if (this.G.view.ready(m.w.map)) this.restore(m.w); else { this.loading = m.w.map; this.lobby(); this.G.view.fetch(m.w.map).then(() => { this.loading = null; if (this.on && !this.playing) this.send('need'); }, () => { this.err = 'Карта не загрузилась. Проверь интернет.'; this.lobby(); }); } } this.lobby(); break;
      case 'v': if (this.room && this.G.vox) this.G.vox.heard(1 - this.me(), m.k, m.d); break;
      case 'need': if (this.playing) this.send('room', { room: this.room, to: m.f, w: this.full() }); break;
      case 'no': if (m.to === this.id && !this.playing) { this.err = String(m.why); this.lobby(); } break;
      case 'load': if (!this.host && this.room && LOOK[m.map]) this.load(m); break;
      case 'got': if (this.host && this.want && m.n === this.want.n) { this.got = true; this.tryGo(); } break;
      case 'go': if (!this.host && this.room && this.G.view.ready(m.map)) { this.room.n = m.n; this.room.names = m.names; this.room.target = m.target; this.begin(m.seed, m.n, this.off === null ? now() + 3500 - this.rtt / 2 : m.at - this.off, m); } break;
      case 'again': if (m.n === this.n) { this.again = true; if (this.G.w && this.G.w.phase === 'end' && !$('#panel').hidden) this.G.results(); this.tryAgain(); } break;
      case 'bye': if (this.playing) { this.gone(); } else if (this.host && this.room) { const k = this.room.seats.indexOf(m.f); if (k >= 0) this.room.seats[k] = null; this.want = this.loading = null; clearTimeout(this.go); this.lobby(); } break;
      case 's': case 'b': case 'r': this.mq.push([m, now()]); if (this.mq.length > 60) this.mq.shift(); break; // разберём в начале своего кадра
    }
  }
  me() { return this.room ? this.room.seats.indexOf(this.id) : 0; }

  /* ---------- матч ---------- */
  launch() { // старший выбирает карту, оба её загружают, и только потом отсчёт
    if (this.want) return; const G = this.G, R_ = this.room; if (R_.map === 'cup') { if (!G.cup || G.cup.w.some(v => v >= G.cup.need)) G.newCup(); } else G.cup = null; const c = G.cup, map = c ? c.next || G.drawMap() : R_.map; if (c) c.next = map; const q = this.want = { map, rule: G.drawRule(R_.rule), n: R_.n + 1 }; this.loading = map; this.got = this.have = false; this.lobby(); this.send('load', q);
    G.view.fetch(map).then(() => { if (this.want === q) { this.have = true; this.tryGo(); } }, () => { if (this.want === q) { this.want = null; this.err = 'Карта не загрузилась. Проверь интернет.'; this.lobby(); } });
  }
  tryGo() {
    const q = this.want, R_ = this.room, c = this.G.cup; if (!q || !this.have || !this.got || !this.on || !R_.seats.every(Boolean)) return; this.want = this.loading = null; if (c) c.next = null;
    const seed = (Math.random() * 2 ** 31) | 0, n = ++R_.n, at = now() + 3500, d = { map: q.map, rule: q.rule, cup: c ? { w: c.w, need: c.need } : null }; this.send('go', { seed, n, at, names: R_.names, target: R_.target, ...d }); this.begin(seed, n, at, d);
  }
  load(m) { if (this.ld !== m.map && !this.playing) { this.loading = m.map; this.lobby(); } this.ld = m.map; this.G.view.fetch(m.map).then(() => { this.ld = null; if (this.on) this.send('got', { n: m.n }); }, () => { this.ld = null; if (!this.playing) { this.err = 'Карта не загрузилась. Проверь интернет.'; this.lobby(); } }); }
  begin(seed, n, at, d) { if (d.cup) this.G.cup = { used: [], next: null, ...(this.G.cup || {}), w: d.cup.w.slice(), need: d.cup.need }; else this.G.cup = null; this.playing = true; this.n = n; this.again = this.mine = false; this.clearLink(); this.at = at; this.G.start('net', { seed, me: this.me(), names: this.room.names, target: this.room.target, map: d.map, rule: d.rule }); this.G.w.pt = 0; this.seen = now(); this.shareVoice(); }
  shareVoice() { const V = this.G.vox; if (!V || this.voiced === this.peer) return; this.voiced = this.peer; V.mine(this.me()).forEach(([k, d], i) => setTimeout(() => { if (this.on) this.send('v', { k, d }); }, 150 + i * 220)); }
  rematch() { this.mine = true; this.send('again', { n: this.n }); this.tryAgain(); }
  tryAgain() { if (this.mine && this.again && this.host) { this.launch(); } else if (this.mine && !this.host) this.send('again', { n: this.n }); }
  gone() { this.playing = false; const G = this.G; G.toMenu(); this.screen(el('h1', '', 'Соперник вышел'), el('p', '', 'Игра закончилась раньше времени.'), this.btn('В меню', '', '', () => G.home())); }
  note(e) { this.evOut.push([++this.evId, e]); if (this.evOut.length > 14) this.evOut.shift(); if (!CALM.includes(e.k)) this.hot = true; }

  // полный снимок мира — для старшего и для вернувшегося
  full() { const w = this.G.w; return { ...this.pack(), n: this.n, seed: w.seed, p: w.p.map(p => ({ ...p })), bot: { ...w.bot }, names: this.room.names, target: w.target, map: w.map, rule: w.mode, cup: this.G.cup ? { w: this.G.cup.w, need: this.G.cup.need } : null }; }
  restore(f) { this.G.cup = f.cup ? { used: [], next: null, ...f.cup } : null; this.playing = true; this.n = f.n; this.clearLink(); this.at = 0; this.G.start('net', { seed: f.seed, me: this.me(), names: f.names, target: f.target, map: f.map, rule: f.rule }); const w = this.G.w; w.p.forEach((p, i) => Object.assign(p, f.p[i])); Object.assign(w.bot, f.bot); w.turn = f.tn; w.sitter = f.sit; w.phase = f.ph; w.pt = f.pt; this.apply(f, true); this.shareVoice(); this.evIn = f.ev.length ? f.ev[f.ev.length - 1][0] : 0; w.door.open = f.ph !== 'play'; if (w.night || w.event && w.event.type === 'dark') this.G.view.setPower(false); }
  pack() {
    const w = this.G.w; return { tn: w.turn, sit: w.sitter, ph: w.phase, pt: r2(w.pt), sc: w.p.map(p => r2(p.score)), ss: w.p.map(p => r2(p.streak)), st: w.p.map(p => p.st), im: w.p.map(p => p.item), k: [w.key.s, r2(w.key.x), r2(w.key.z), r2(w.key.y), r2(w.key.vx), r2(w.key.vz), r2(w.key.vy), r2(w.key.t), w.key.spot], dp: r2(w.door.prog), cc: [r2(w.choke), r2(w.chokeCd)], it: w.items.map(o => [o.id, o.it, o.x, o.z, r2(o.t)]), sp: w.spots.map(o => [o.id, o.k, o.by, r2(o.x), r2(o.z), o.r, r2(o.t), o.life]), fl: w.fly.map(o => [o.id, o.by, o.robot ? 1 : 0, r2(o.x), r2(o.z), r2(o.y), r2(o.vx), r2(o.vz), r2(o.vy), r2(o.t)]), e: w.event ? [w.event.type, r2(w.event.t), w.event.a] : null, pc: w.parcel ? [w.parcel.x, w.parcel.z, r2(w.parcel.t)] : null, bs: w.bs || null, bl: w.bot.slow ? 1 : 0, nx: [r2(w.nextEvent), r2(w.itemT), w.lastEvent, w.nid], wn: w.winner, lx: w.sitter >= 0 ? [r2(w.p[1 - w.sitter].lx || 0), r2(w.p[1 - w.sitter].lz || 0)] : null, ev: this.evOut };
  }
  body(p) { return [r2(p.x), r2(p.z), r2(p.y), r2(p.vx), r2(p.vz), r2(p.vy), r2(p.fx), r2(p.fz), p.ground ? 1 : 0, r2(p.stun), p.how, r2(p.inv), r2(p.tea), p.slow ? 1 : 0, p.knock ? 1 : 0, r2(Math.max(0, p.tk))]; }
  apply(m, all) { // мир глазами того, кто сейчас решает
    const w = this.G.w; m.sc.forEach((v, i) => { w.p[i].score = v; w.p[i].streak = m.ss[i]; w.p[i].item = m.im[i]; w.p[i].st = m.st[i]; }); const k = w.key; [k.s, k.x, k.z, k.y, k.vx, k.vz, k.vy, k.t, k.spot] = m.k; this.dp = m.dp; if (all) w.door.prog = m.dp;[w.choke, w.chokeCd] = m.cc; w.items = m.it.map(o => ({ id: o[0], it: o[1], x: o[2], z: o[3], t: o[4] })); w.spots = m.sp.map(o => ({ id: o[0], k: o[1], by: o[2], x: o[3], z: o[4], r: o[5], t: o[6], life: o[7] })); w.fly = m.fl.map(o => ({ id: o[0], by: o[1], robot: !!o[2], x: o[3], z: o[4], y: o[5], vx: o[6], vz: o[7], vy: o[8], t: o[9] })); w.event = m.e ? { type: m.e[0], t: m.e[1], a: m.e[2], caught: (w.event && w.event.type === m.e[0] && w.event.caught) || [false, false] } : null; w.parcel = m.pc ? { x: m.pc[0], z: m.pc[1], t: m.pc[2] } : null;[w.nextEvent, w.itemT, w.lastEvent, w.nid] = m.nx; w.bot.slow = !!m.bl; w.winner = m.wn; if (m.bs) { if (!all && m.bs.n > this.bsIn && w.sitter === this.G.me) { const b = w.bot; b.stun = Math.max(.1, m.bs.sec - this.lag()); b.how = m.bs.how; b.dash = 0; if (m.bs.how !== 'slap') { b.vx *= .2; b.vz *= .2; } } this.bsIn = m.bs.n; w.bs = m.bs; }
  }
  lag() { return clamp(this.rtt / 2000, .02, .3); }
  events(L) { const w = this.G.w; for (const [id, e] of L) if (id > this.evIn) { this.evIn = id; if (e.k === 'hit' && w.sitter === this.G.me) { w.bot.vx *= .35; w.bot.vz *= .35; w.bot.dash = 0; } if (e.k === 'use' && e.robot && e.it === 'tea' && w.sitter === this.G.me) w.bot.tea = R.tea; if (e.k === 'shove' && e.i === this.G.me) { fall(w, w.p[e.i], e.nx, e.nz, 'hit', 4.6, 2.6); } if (e.k !== 'phase') this.inb.push(e); } }
  state(m) {
    const w = this.G.w, me = this.G.me; if (!this.playing || !w) return; if (m.n !== this.n) return; if (m.tn < w.turn) return; const L = this.lag();
    if (m.tn > w.turn) { // дверь открыли — роли меняются
      if (m.ph === 'swap' || m.ph === 'enter' || m.ph === 'play') { const from = m.ph === 'enter' || m.tn === 1 ? -1 : 1 - m.sit; w.turn = m.tn - 1; seat(w, m.sit, from); if (from >= 0 && m.lx) { const q = w.p[from]; q.lx = m.lx[0]; q.lz = m.lx[1]; } w.pt = m.ph === 'play' ? 9 : m.pt + L; } m.sc.forEach((v, i) => { w.p[i].score = v; w.p[i].st = m.st[i]; }); this.rem = null; this.bsIn = m.bs ? m.bs.n : this.bsIn; w.bs = m.bs || w.bs; [w.nextEvent, w.itemT, w.lastEvent, w.nid] = m.nx; m.im.forEach((v, i) => { w.p[i].item = v; }); this.events(m.ev); return; }
    if (m.q <= this.lastQ) return; this.lastQ = m.q; if (w.sitter === me && (m.ph === 'play' || m.ph === 'end')) { if (w.phase !== 'play' && w.phase !== 'end') return; this.apply(m); if (m.r) this.rem = { t: this.mt, kind: 'run', a: m.r }; this.events(m.ev); if (m.ph === 'end' && w.phase === 'play') { w.p[m.wn].score = w.target; w.door.open = true; setPhase(w, 'end'); } } else this.events(m.ev);
  }
  avatar(m) { const w = this.G.w; if (!this.playing || !w || m.n !== this.n) return; if (m.t === 'r') { if (w.phase === 'race' || w.phase === 'count') { this.rem = { t: this.mt, kind: 'run', a: m.r }; if (m.rc && !this.reach[1 - this.G.me]) this.reach[1 - this.G.me] = this.off === null ? now() - this.rtt / 2 : m.rc - this.off; } this.events(m.ev); return; } if (m.tn !== w.turn || w.sitter === this.G.me) return; if (m.q <= this.lastQ) return; this.lastQ = m.q; this.rem = { t: this.mt, kind: 'bot', a: m.b, bn: m.bn }; if (m.un > this.unIn) { this.unIn = m.un; if (w.phase === 'play') { const n = w.ev.length; use(w, w.sitter); for (const e of w.ev.slice(n)) this.note(e); } } this.events(m.ev); }
  // дорисовать соперника вперёд на задержку, мягко сводя расхождения
  chase(o, tx, tz, vx, vz, dt, k) { o.x += vx * dt; o.z += vz * dt; const d = hyp(tx - o.x, tz - o.z); if (d > 2.6) { o.x = tx; o.z = tz; } else { const q = 1 - Math.exp(-k * dt); o.x += (tx - o.x) * q; o.z += (tz - o.z) * q; } }
  remote(dt) {
    const w = this.G.w, m = this.rem, sit = w.sitter === this.G.me, L = clamp((m ? (now() - m.t) / 1000 : 0) + this.lag(), 0, .3); if (!m) return;
    if (m.kind === 'run') { const p = w.p[1 - this.G.me], a = m.a; const wasG = p.ground, wasS = p.stun; p.vx = a[3]; p.vz = a[4]; p.fx = a[6]; p.fz = a[7]; p.stun = Math.max(0, a[9] - L); p.how = a[10]; p.inv = a[11]; p.tea = a[12]; p.slow = !!a[13]; p.knock = !!a[14]; p.tk = a[15]; let y = a[2], vy = a[5], g = !!a[8]; if (!g) { y += vy * L - R.grav * L * L / 2; vy -= R.grav * L; if (y <= 0) { y = 0; g = true; } } p.y += (y - p.y) * Math.min(1, dt * 26); p.vy = vy; p.ground = g; if (g) p.y = Math.max(0, Math.abs(p.y - a[2]) < .3 && a[8] ? a[2] : p.y); const f = a[9] > 0 ? .45 : 1; this.chase(p, a[0] + a[3] * L * f, a[1] + a[4] * L * f, a[3] * f, a[4] * f, dt, 13); collide(w, p, R.rr, 'run', p.y); }
    else { const b = w.bot, a = m.a, ack = m.bn >= ((w.bs && w.bs.n) || 0); if (b.stun > 0) { b.stun -= dt; if (b.stun <= 0) { b.stun = 0; b.how = ''; emit(w, 'botup'); } } b.fx = a[4]; b.fz = a[5]; b.cd = a[7]; b.bat = a[8]; b.tea = a[9]; b.charging = !!a[10]; if (b.stun > 0 && !ack) { b.vx = b.vz = 0; return; } if (ack && a[11] > 0 && b.stun <= 0 && a[12] === 'bonk') { b.stun = a[11]; b.how = 'bonk'; } b.dash = b.stun > 0 ? 0 : Math.max(0, a[6] - L); b.vx = a[2]; b.vz = a[3]; const lead = a[6] > 0 ? Math.min(L, a[6] + .05) : L; const go = L <= lead ? 1 : 0; this.chase(b, a[0] + a[2] * lead, a[1] + a[3] * lead, a[2] * go, a[3] * go, dt, 15); collide(w, b, R.botR, 'bot', 0); b.vx = a[2]; b.vz = a[3]; }
  }
  race(inp, dt) {
    const w = this.G.w, me = this.G.me, p = w.p[me], q = w.p[1 - me]; stepRunner(w, p, inp[me], dt); this.remote(dt); const dx = q.x - p.x, dz = q.z - p.z, d = hyp(dx, dz) || 1e-4, nx = dx / d, nz = dz / d;
    if (d < .72 && p.tk > 0 && q.stun <= 0 && !this.hitT) { this.hitT = 1; const e = { k: 'shove', i: 1 - me, nx: r2(nx), nz: r2(nz) }; this.note(e); w.ev.push(e); q.stun = .8; } if (p.tk <= 0) this.hitT = 0; if (d < .54 && q.stun <= 0) { p.x -= nx * (.54 - d); p.z -= nz * (.54 - d); }
    const D = MAP.doorSpot; if (!this.reach[me] && p.stun <= 0 && hyp(p.x - D.x, p.z - D.z) < .5) this.reach[me] = now(); if (!this.host) return; const [a, b] = this.reach; const first = a && b ? Math.min(a, b) : a || b; if (first && ((a && b) || now() - first > this.rtt * .6 + 90)) { const i = a && b ? (a <= b ? 0 : 1) : a ? 0 : 1; const o = w.p[1 - i]; o.stun = 0; o.how = ''; o.tk = 0; seat(w, i, -1); this.rem = null; }
  }
  step(inp, dt) {
    const w = this.G.w, me = this.G.me; if (!this.playing) return; const quiet = (now() - this.seen) / 1000; this.wait(quiet > 2.6 && w.phase !== 'end'); for (const [m, t] of this.mq.splice(0)) { this.mt = t; if (m.t === 's') this.state(m); else this.avatar(m); } if (this.stall) { this.out(dt); return; }
    const before = w.ev.length; if (w.phase === 'count') { const left = (this.at - now()) / 1000; w.pt = Math.max(0, 3 - left); if (left <= 0) setPhase(w, 'race'); }
    else if (w.phase === 'race') { w.t += dt; w.pt += dt; this.race(inp, dt); }
    else { const sit = w.sitter === me; w.remote = sit ? 'runner' : 'bot'; w.auth = !sit; if (sit && inp[me].b) { if (w.p[me].item && w.bot.stun <= 0) this.un++; inp[me].b = false; } inp[1 - me] = { x: 0, z: 0, a: false, b: false }; if (w.phase === 'play') this.remote(dt); const tn = w.turn, ph = w.phase; step(w, inp, dt); if (sit && w.phase === 'play') { for (const f of w.fly) { f.x += f.vx * dt; f.z += f.vz * dt; } for (const s of w.spots) s.t += dt; if (w.event) { const e = w.event; e.t += dt; if (e.type === 'apples') for (const q of apples(e.a)) if (e.t >= q.t && e.t - dt < q.t) this.inb.push({ k: 'apple', x: q.x, z: q.z }); } if (w.parcel) w.parcel.t += dt; const k = w.key; if (k.s === 'air') { k.vy -= 14 * dt; k.x += k.vx * dt; k.z += k.vz * dt; k.y = Math.max(0, k.y + k.vy * dt); } w.door.prog += (this.dp - w.door.prog) * Math.min(1, dt * 14); } if (w.turn !== tn || w.phase !== ph) { this.rem = null; this.lastQ = -1; this.unIn = this.un = 0; this.hot = true; this.dp = 0; this.seen = Math.max(this.seen, now() - 800); } }
    // свои события — сопернику
    for (let i = before; i < w.ev.length; i++) { const e = w.ev[i]; if (e.k === 'phase' || e.k === 'shove' || e.k === 'apple') continue; if ((w.phase === 'swap' || w.phase === 'enter') && (e.k === 'slam' || e.k === 'thump' || e.k === 'go')) continue; if (e.k === 'go') continue; const mine = w.phase === 'race' || w.phase === 'count' || w.auth || ['dash', 'wall', 'bonk', 'charge', 'full', 'nodash'].includes(e.k); if (mine && e.k !== 'nodash') this.note(e); }
    if (this.inb.length) { w.ev.push(...this.inb); this.inb.length = 0; } this.out(dt);
  }
  out(dt) {
    const w = this.G.w, me = this.G.me, race = w.phase === 'count' || w.phase === 'race', play = w.phase === 'play', o = race || w.sitter !== me ? w.p[me] : w.bot; this.gap += dt; if ((race || play) && this.sv && hyp(o.vx - this.sv[0], o.vz - this.sv[1]) > 1.7) this.hot = true;
    if (this.gap < (this.hot ? FAST : 1 / (race || play ? HZ : 4))) return; this.gap = 0; this.hot = false; this.sv = [o.vx, o.vz]; const q = ++this.q, n = this.n; if (race) { this.send('r', { q, n, r: this.body(w.p[me]), rc: this.reach[me] || 0, ev: this.evOut }); return; }
    const boss = w.sitter !== me || ((w.phase === 'enter') && this.host) || (w.phase === 'swap'); if (boss) this.send('s', { q, n, r: w.sitter !== me ? this.body(w.p[me]) : null, ...this.pack() });
    if (w.sitter === me && w.phase === 'play') { const b = w.bot; this.send('b', { q, n, tn: w.turn, b: [r2(b.x), r2(b.z), r2(b.vx), r2(b.vz), r2(b.fx), r2(b.fz), r2(Math.max(0, b.dash)), r2(b.cd), r2(b.bat), r2(b.tea), b.charging ? 1 : 0, r2(b.stun), b.how], bn: this.bsIn, un: this.un, ev: this.evOut }); }
  }
  wait(on) { if (on === this.stall) return; this.stall = on; let o = $('#stall'); if (on) { if (!o) { o = el('div'); o.id = 'stall'; o.setAttribute('data-ui', ''); o.style.cssText = 'position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:14px;background:rgba(14,11,32,.72);font:800 19px var(--ui);text-align:center;padding:16px'; const x = this.btn('Выйти', '', 'alt', () => this.G.toMenu()); o.append(el('span', '', 'Связь с соперником пропала. Ждём…'), x); $('#stage').append(o); } } else if (o) o.remove(); }
}
