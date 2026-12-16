from build import *

for n, g, s, p in parts:
    m = (masters[n] if n in masters else M.compose([a for c, a in s])).rotate(p)
    m = m.translate([0, 0, -m.bounding_box()[2]])
    prev = m.slice(0.1)
    print(n, "initial", [(round(a.area(), 1)) for a in prev.decompose()])
    for h in np.arange(0.3, m.bounding_box()[5], 0.2):
        cur = m.slice(h)
        for a in cur.decompose():
            if (a ^ prev).area() == 0 and a.area() > 0.01:
                raise ValueError("island", round(h, 2), a.bounds(), a.area())
        prev = cur
