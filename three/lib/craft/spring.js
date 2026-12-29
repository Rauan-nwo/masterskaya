// Качание волос, подола, шарфа: цепочка точек на затухающих пружинах.
// Каждое звено тянется туда, где его держало бы тело без качания (goal), и приходит с опозданием.
//   ускорение = (goal − tip)·stiff² − 2·damping·stiff·speed + air·wind + gravity
// потом звено возвращается на длину кости, сгиб ограничивается мягко, точка выталкивается из тела.
// Числа — из raw/research/2026-12-27-code-character-tools.md (anime-pilot, MIT). Без three.js: точки — массивы [x,y,z].

export const PRESET = {
  longHair: { stiff: [17, 9], damping: 0.60, bend: 15 },
  frontLock: { stiff: [25, 15], damping: 0.68, bend: 11 },
  coat: { stiff: [15, 9], damping: 0.50, bend: 11 },
};
export const MAX_STEP = 0.008; // секунд; длиннее — пружина дёргается

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = (a) => Math.hypot(a[0], a[1], a[2]);
const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

// выталкивает точку из капсулы {a, b, r}
function outOf(p, c) {
  const ab = sub(c.b, c.a), k = Math.max(0, Math.min(1, dot(sub(p, c.a), ab) / (dot(ab, ab) || 1)));
  const q = add(c.a, mul(ab, k)), d = sub(p, q), l = len(d);
  return l >= c.r || l < 1e-9 ? p : add(q, mul(d, c.r / l));
}

export class Chain {
  // o: { stiff: [у корня, у кончика], damping, bend (градусов на звено), soft (доля сгиба сверх предела, которая остаётся) }
  constructor(o = PRESET.longHair) { this.o = { soft: 0.3, air: 0, gravity: [0, 0, 0], ...o }; this.t = null; }

  // goalsAt(t) → точки цепочки, [0] — корень (жёстко на теле). bodyAt(t) → капсулы тела. windAt(t) → ветер [x,y,z], м/с.
  reset(t, goalsAt) { const g = goalsAt(t); this.p = g.map((x) => [...x]); this.v = g.map(() => [0, 0, 0]); this.t = t; }

  // Кадры могут идти в любом порядке, а пружина помнит прошлое: считаем от начала плана t0 до t.
  // Подряд идущие кадры досчитываются с места.
  at(t, t0, goalsAt, bodyAt = () => [], windAt = () => [0, 0, 0]) {
    if (this.t === null || t < this.t - 1e-9) this.reset(t0, goalsAt);
    while (this.t < t - 1e-9) { const dt = Math.min(MAX_STEP, t - this.t); this.step(dt, goalsAt(this.t + dt), bodyAt(this.t + dt), windAt(this.t + dt)); this.t += dt; }
    return this.p;
  }

  step(dt, g, body, wind) {
    const { stiff, damping, bend, soft, air, gravity } = this.o, n = g.length, lim = (bend * Math.PI) / 180;
    this.p[0] = [...g[0]]; this.v[0] = [0, 0, 0];
    for (let i = 1; i < n; i++) {
      const k = stiff[0] + ((stiff[1] - stiff[0]) * i) / (n - 1);
      const acc = add(add(add(mul(sub(g[i], this.p[i]), k * k), mul(this.v[i], -2 * damping * k)), mul(wind, air)), gravity);
      this.v[i] = add(this.v[i], mul(acc, dt));
      let p = add(this.p[i], mul(this.v[i], dt));
      // длина кости
      const L = len(sub(g[i], g[i - 1]));
      let d = norm(sub(p, this.p[i - 1]));
      // мягкий предел сгиба относительно направления, которое держало бы тело
      const rest = norm(sub(g[i], g[i - 1])), c = Math.max(-1, Math.min(1, dot(d, rest))), ang = Math.acos(c);
      if (ang > lim) {
        const want = lim + (ang - lim) * soft, side = norm(sub(d, mul(rest, c)));
        d = add(mul(rest, Math.cos(want)), mul(side, Math.sin(want)));
      }
      p = add(this.p[i - 1], mul(d, L));
      for (const cap of body) p = outOf(p, cap);
      this.v[i] = mul(sub(p, this.p[i]), 1 / dt);
      this.p[i] = p;
    }
  }
}
