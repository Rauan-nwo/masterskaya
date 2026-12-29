// Шаг числами: какой цикл и какая доля опоры нужны при данной скорости героя.
// Для проверки «скорость героя соответствует шагу» и для выбора клипа. Числа приняты автором anime-pilot (MIT)
// на героине ростом 1,70 м; для другого роста длину шага умножать на рост / 1,70.
// speed м/с, cycle — секунд на два шага, stay — доля цикла, когда стопа стоит,
// lean — наклон груди вперёд, градусов; swing — мах плеча назад/вперёд; bend — локоть сзади/спереди.

export const GAITS = [
  { name: 'stroll', speed: 0.75, cycle: 1.24, stay: 0.57, knee: 63, lean: 0, twist: 3.5, swing: [-13, 8], bend: [10, 20] },
  { name: 'walk', speed: 1.45, cycle: 0.93, stay: 0.55, knee: 62, lean: 1.5, twist: 6, swing: [-25, 17], bend: [11, 34] },
  { name: 'trot', speed: 3.0, cycle: 0.74, stay: 0.29, knee: 86, lean: 7, twist: 6, swing: [-38, 16], bend: [46, 84] },
  { name: 'jog', speed: 4.4, cycle: 0.68, stay: 0.23, knee: 90, lean: 11, twist: 7, swing: [-52, 22], bend: [50, 106] },
  { name: 'run', speed: 5.7, cycle: 0.63, stay: 0.19, knee: 102, lean: 15, twist: 7.5, swing: [-56, 27], bend: [56, 108] },
  { name: 'sprint', speed: 7.0, cycle: 0.585, stay: 0.165, knee: 104, lean: 20, twist: 8, swing: [-60, 36], bend: [62, 110] },
];

// Шаг для скорости: числа между двумя соседними строками таблицы.
export function gaitFor(speed, height = 1.7) {
  const v = speed * (1.7 / height), G = GAITS;
  if (v <= G[0].speed) return { ...G[0], speed };
  if (v >= G[G.length - 1].speed) return { ...G[G.length - 1], speed };
  let i = 0; while (G[i + 1].speed < v) i++;
  const a = G[i], b = G[i + 1], k = (v - a.speed) / (b.speed - a.speed), mix = (x, y) => x + (y - x) * k;
  return { name: k < 0.5 ? a.name : b.name, speed, cycle: mix(a.cycle, b.cycle), stay: mix(a.stay, b.stay), knee: mix(a.knee, b.knee), lean: mix(a.lean, b.lean), twist: mix(a.twist, b.twist), swing: [mix(a.swing[0], b.swing[0]), mix(a.swing[1], b.swing[1])], bend: [mix(a.bend[0], b.bend[0]), mix(a.bend[1], b.bend[1])] };
}

// Шагов в минуту и длина одного шага в метрах при этой скорости.
export const cadence = (g) => 120 / g.cycle;
export const stepLength = (g) => (g.speed * g.cycle) / 2;
