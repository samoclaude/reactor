// Оружие в числах и окраски. Урон считается от 100 здоровья.
// pen — какая доля урона проходит через броню; sp — разброс от бедра и в прицеле (доля высоты экрана), far — с какой дальности (м) урон начинает падать и где остаётся половина
export const ORDER = ['berkut', 'osa', 'bars', 'tulpar', 'sunkar'];
export const GUNS = {
  berkut: { n: 'Беркут', t: 'Пистолет', d: 'Точный и злой. Пять попаданий, два в голову.', auto: 0, rpm: 300, dmg: 23, head: 2.0, limb: .8, pen: 0.6, mag: 9, rel: 1.5, relE: 1.75, sp: [.030, .006], far: [6, 14], zoom: 1.28, ads: .16, bars: [62, 38, 78] },
  osa: { n: 'Оса', t: 'Пистолет-пулемёт', d: 'Поливает вблизи, на бегу самое то.', auto: 1, rpm: 780, dmg: 9, head: 1.5, limb: .85, pen: 0.62, mag: 30, rel: 1.75, relE: 2.0, sp: [.050, .020], far: [3.5, 8], zoom: 1.22, ads: .14, bars: [36, 92, 46] },
  bars: { n: 'Барс', t: 'Автомат', d: 'Золотая середина: и вблизи, и через комнату.', auto: 1, rpm: 540, dmg: 14, head: 1.6, limb: .8, pen: 0.8, mag: 25, rel: 1.95, relE: 2.25, sp: [.042, .011], far: [7, 16], zoom: 1.35, ads: .19, bars: [52, 72, 66] },
  tulpar: { n: 'Тулпар', t: 'Дробовик', d: 'Подбеги поближе, и всё решится за выстрел-два.', auto: 0, rpm: 66, dmg: 9, pellets: 9, head: 1.25, limb: .9, pen: 0.72, mag: 7, rel: .5, shells: 1, sp: [.085, .062], far: [2.2, 5], zoom: 1.15, ads: .18, bars: [94, 20, 26] },
  sunkar: { n: 'Сункар', t: 'Снайперка', d: 'Оптика и один точный выстрел. В голову выбивает сразу.', auto: 0, rpm: 44, dmg: 72, head: 2.0, limb: .7, pen: 0.97, mag: 5, rel: 2.3, relE: 2.6, sp: [.110, .001], far: [30, 60], zoom: 3, scope: 1, ads: .24, bars: [100, 14, 98] },
  // нож в списке стволов нет: он всегда при себе, бьёт отдельной кнопкой. cd — мс между ударами, reach — докуда достаёт (м)
  knife: { n: 'Нож', t: 'Нож', d: 'Всегда с собой. Только вблизи.', auto: 0, rpm: 100, dmg: 45, head: 1.3, limb: 1, pen: .85, mag: 1, rel: 1, sp: [0, 0], far: [9, 10], zoom: 1, ads: .2, bars: [60, 40, 5], cd: 560, reach: 2.1 },
};
// Окраски: a,b,c — рисунок, d — второй цвет, e — акцент, g — свет, p — узор, s — размер плитки в см
export const SKINS = [
  { id: 'alau', n: 'Алау', p: 'plain', a: '#FF5A2B', b: '#D4260C', c: '#FFFFFF', d: '#20222E', e: '#C6F52B', g: '#C6F52B', s: 42, sh: .36, price: 0 },
  { id: 'kok', n: 'Кобальт', p: 'plain', a: '#2F3BFF', b: '#15188F', c: '#FFFFFF', d: '#1B1D2A', e: '#C6F52B', g: '#C6F52B', s: 42, sh: .38, price: 0 },
  { id: 'shok', n: 'Уголёк', p: 'lines', a: '#25272D', b: '#34373F', c: '#FF5A36', d: '#17181C', e: '#FF5A36', g: '#FF6A3C', s: 26, sh: .5, price: 40 },
  { id: 'jolb', n: 'Жолбарс', p: 'tiger', a: '#FF8A1F', b: '#17110C', c: '#FFFFFF', d: '#1A1613', e: '#FFF1DC', g: '#FFB02E', s: 18, sh: .36, price: 60 },
  { id: 'qar', n: 'Қар', p: 'digi', a: '#E9EEF2', b: '#A9B7C4', c: '#54708C', d: '#C3CDD6', e: '#2AA8FF', g: '#58C8FF', s: 20, sh: .46, price: 90 },
  { id: 'neon', n: 'Неон', p: 'hex', a: '#2A1038', b: '#FF3D8B', c: '#34E7E4', d: '#1A0C24', e: '#34E7E4', g: '#FF4FA0', s: 13, sh: .3, price: 140 },
  { id: 'oyu', n: 'Ою', p: 'oyu', a: '#0E5F5B', b: '#F0BE4A', c: '#F0BE4A', d: '#0A2F2F', e: '#F0BE4A', g: '#FFD36A', s: 7.6, sh: .28, price: 200 },
];
export const skin = id => SKINS.find(s => s.id === id) || SKINS[0];
/** множитель урона от дальности в метрах */
export function falloff(g, m) { const [a, b] = GUNS[g].far; if (m <= a) return 1; const k = (m - a) / (b - a); return Math.max(.3, 1 - .5 * k); }
