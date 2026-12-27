// Имена: каждый вписывает своё, готовых имён в игре нет. Пока не вписал, зовётся «Игрок 1» или «Игрок 2».
export const MAX = 12;
export const clean = v => Array.from(String(v === undefined || v === null ? '' : v).replace(/[\u0000-\u001f\u007f|<>]/g, '').replace(/\s+/g, ' ').trim()).slice(0, MAX).join('').trim();
export const or = (v, i) => clean(v) || `Игрок ${i + 1}`;
// в записанных репликах вслух звучат только эти два имени, остальным кричим без имени
const SAID = ['темирлан', 'ернур']; export const said = (n, i) => clean(n).toLowerCase() === SAID[i];
export const short = n => (/^Игрок \d$/.test(n) ? 'И' + n.slice(-1) : Array.from(n.replace(/\s/g, '')).slice(0, 3).join('').toUpperCase());
// длинное имя в узком поле не обрезаем, а пишем мельче; пока его правят, размер обычный
let cx = null; export function fit(e) { e.style.fontSize = ''; if (document.activeElement === e || !e.value || !e.clientWidth) return; const s = getComputedStyle(e), px = parseFloat(s.fontSize); cx = cx || document.createElement('canvas').getContext('2d'); cx.font = `${s.fontWeight} ${px}px ${s.fontFamily}`; const w = cx.measureText(e.value).width * 1.02 + 2; if (w > e.clientWidth) e.style.fontSize = Math.max(10.5, px * e.clientWidth / w).toFixed(1) + 'px'; }
const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
// поле «Твоё имя» и выбор героя — общее для онлайна и игры с ботом
export function who(S, pics, save, o = {}) {
  const box = el('div', 'whob'), lab = el('label', 'nmf'), inp = el('input'), note = el('p', 'bad', ''); inp.id = 'myName'; inp.placeholder = 'Впиши имя'; inp.maxLength = MAX; inp.autocomplete = 'nickname'; inp.value = clean(S.name) || clean(S.names[S.me]); lab.append(el('span', '', 'Твоё имя'), inp); note.hidden = true; box.append(lab, note);
  const keep = () => { const v = clean(inp.value); inp.value = v; if (v !== S.name) { S.name = v; save(); } return v; }; inp.addEventListener('change', keep); inp.addEventListener('input', () => { note.hidden = true; lab.classList.remove('ask'); }); inp.addEventListener('keydown', e => { if (e.key === 'Enter') { inp.blur(); if (o.enter) o.enter(); } });
  if (!o.nohero) { const row = el('div', 'heros'); row.setAttribute('role', 'radiogroup'); row.setAttribute('aria-label', 'За кого играешь'); const B = [0, 1].map(i => { const b = el('button', 'hero' + (i ? ' b' : '')), im = el('img'); b.type = 'button'; b.setAttribute('role', 'radio'); im.src = pics['h' + i]; im.alt = ''; b.append(im, el('span', '', i ? 'В капюшоне' : 'В кепке')); b.addEventListener('click', () => { S.me = i; save(); mark(); }); row.append(b); return b; }); const mark = () => B.forEach((b, i) => { b.classList.toggle('on', S.me === i); b.setAttribute('aria-checked', S.me === i); }); mark(); box.append(row); }
  return { box, keep, ok() { if (keep()) return true; note.textContent = 'Сначала впиши имя'; note.hidden = false; lab.classList.add('ask'); inp.focus(); return false; } };
}
