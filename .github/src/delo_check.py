"""Галочка в логотипе Delo для телефонов: каждый кадр отдельная фигура, показывает её CSS. Старый Safari на айфоне
не играл прежнюю анимацию (подмену контура) в картинке, выбранной через <picture> (Олег, 23.12)."""
def check(frames, dur, paper):
    css, body = '.q{visibility:hidden}', ''
    for k, (t, f) in enumerate(frames):
        a, b = t / dur * 100, frames[k + 1][0] / dur * 100 if k + 1 < len(frames) else 100
        on = '0%{visibility:visible}' if a < .01 else f'0%{{visibility:hidden}}{a:.3f}%{{visibility:visible}}'
        off = f'{b:.3f}%,100%{{visibility:hidden}}' if b < 99.99 else '100%{visibility:visible}'
        css += f'@keyframes q{k}{{{on}{off}}}.q{k}{{animation:q{k} {dur}s step-end infinite}}'
        body += f'<g class="q q{k}"><path fill="{paper}" d="{f[0]}"/><path fill="{f[2]}" d="{f[1]}"/></g>'
    return css, body
