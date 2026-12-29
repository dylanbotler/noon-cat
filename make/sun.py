"""Height of the sun at solar noon on the 21st, 45 N, 0 E, 2027; plus the four turning points and moons."""
import ephem, json, math, sys
o = ephem.Observer(); o.lat, o.lon, o.pressure = '45', '0', 0
out = []
for m in range(1, 13):
    o.date = f'2027/{m}/21 06:00'; o.date = o.next_transit(ephem.Sun()); s = ephem.Sun(o)
    out.append(dict(month=m, height=round(math.degrees(s.alt), 2)))
json.dump(out, open(sys.argv[1]+'/sun.json', 'w')); print(out)
d = ephem.Date('2027/1/1'); marks = {}
for f, n in ((ephem.next_equinox,'equinox'),(ephem.next_solstice,'solstice')):
    e = f(d); print(n, e); print(n, f(e+1))
for f, n in ((ephem.next_new_moon,'new'),(ephem.next_full_moon,'full')):
    e = ephem.Date('2026/12/31 23:59')
    while True:
        e = f(e)
        if e >= ephem.Date('2028/1/1'): break
        marks.setdefault(n, []).append(str(ephem.Date(e)).split()[0]+' '+str(ephem.Date(e)).split()[1]); e = ephem.Date(e+1)
json.dump(marks, open(sys.argv[1]+'/moon.json', 'w')); print(marks)
