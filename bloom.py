# bloom.py — «для тебя»: светящаяся роза из символов
import math

WORD = "·•∙∘░▒░∙•·"                     # алфавит точечной матрицы
DURATION, DISSOLVE_AT = 15.0, 10.9
RINGS = [                               # k, радиус, охват, поворот, изгиб, блик
    (3, 0.20, 0.98, 0.30, 0.00, 1.00),
    (5, 0.42, 0.97, 0.90, 0.20, 1.00),
    (5, 0.63, 0.97, 2.00, 0.26, 1.00),
    (5, 0.82, 0.97, 3.10, 0.22, 1.00),
    (6, 1.00, 0.98, 4.40, 0.16, 1.00),
    (8, 0.985, 1.20, 0.55, 0.05, 0.42),  # дальние лепестки: только силуэт
]
LIGHT_A = -2.25                         # свет падает с верхнего левого края
TAU = 2 * math.pi


def wrap(a):                            # угол в диапазон (-pi, pi]
    return (a + math.pi) % TAU - math.pi


def light_at(theta):
    return 0.92 + 0.12 * math.cos(theta - LIGHT_A)


def shade(tc, x, y, theta, rho, b, ring, i):
    """Яркость ячейки (x, y) на лепестке i кольца ring; None — мимо."""
    k, fac, cover, rot, skew, rimk = ring
    h = hash01(ring * 17.13 + i * 5.71 + 1.7)
    rt = fac * mix(0.42, 1.0, b) * (1 + 0.16 * (h - 0.5))    # радиус кончика
    a = math.pi / k * mix(1.0, cover, b) * (1 + 0.28 * (h - 0.5))
    phi = rot + TAU * i / k + 0.3 * (h - 0.5) + 0.55 * ring + 0.1 * tc
    psi = wrap(theta - phi) - skew * (rho - 0.26 * rt) * 4.6
    rr = rt * (1 - 0.16 * min(abs(psi / a), 1.2) ** 2 + 0.12 * psi / a)
    u = (rho - 0.26 * rt) / max(rr - 0.26 * rt, 1e-4)        # 0 основание, 1 край
    hw = a * math.sin(0.5 * math.pi * clamp01(u)) ** 0.8     # лепесток-веер
    if not (0 < u <= 1 and abs(psi) < hw):
        return None                                          # здесь ляжет тень
    body = 0.25 + 0.19 * u ** 1.2                            # тёмная чашечка -> свет
    taper = 0.45 + 0.55 * (1 - min(abs(psi) / hw, 1.0) ** 2)
    lip = sstep(0.60, 0.93, u) * (1 - 0.25 * sstep(0.985, 1.0, u))
    rim = 0.80 + 0.26 * math.cos(theta - LIGHT_A)            # отворот ловит свет
    side = 0.20 * sstep(0.76, 1.0, abs(psi) / hw) * (1 - 0.35 * sstep(0.7, 1.0, u))
    v = (body * light_at(theta) + 0.90 * rimk * lip * taper * rim + side * light_at(theta))
    v *= (0.9 + 0.2 * hash01(h * 5.5)) * (1 - 0.28 * sstep(0.30, 0.50, u) * (1 - sstep(0.52, 0.60, u)))
    return clamp(v, 0.05, 1.30)


def render(screen, tc):
    b = ease((tc - 1.0) / 2.5)
    dark = [[0.0] * screen.cols for _ in range(screen.rows)]
    for ring in range(len(RINGS) - 1, -1, -1):               # снаружи внутрь
        k, _, _, rot, _, _ = RINGS[ring]
        for i in range(k):
            for x, y in grid(128, 120):
                theta, rho = polar(x, y, yaw=0.1 * tc)       # координаты розетки
                v = shade(tc, x, y, theta, rho, b, RINGS[ring], i)
                if v is None:
                    dark[y][x] *= 0.72                       # мягкая тень на нижний слой
                    continue
                dark[y][x] = v
                ch = WORD[(x + y * 3) % len(WORD)]
                screen.put(x, y, ch, pink(v), x, y)
    screen.stamens(orange, grow=0.45 + 0.55 * b)              # оранжевая сердцевина
    screen.glow(radius=5, strength=0.36)
    screen.bokeh(tc)


def dissolve(screen, tc, dt):
    for p in screen.particles(start=DISSOLVE_AT, sweep=2.3):
        age = tc - p.born
        p.x += (p.vx + 26 * age) * dt + 60 * age * dt
        p.y += (-20 + 40 * p.rnd + 3 * math.sin(age * 4.4 + p.phase)) * dt
        p.fade(1.45)


def main():
    screen = Screen(title="для тебя:", width=480, height=854)
    typing = Typewriter("для тебя:", start=0.35, delay=0.14)
    while screen.open:
        t, dt = screen.time, screen.dt
        screen.title(typing.text(t))
        tc = t % DURATION
        render(screen, tc) if tc < DISSOLVE_AT else dissolve(screen, tc, dt)
        screen.flip(fps=60)


if __name__ == "__main__":
    main()
