"""Lay out the calendar: python3 make/pages.py CHROME. Reads big/*.jpg, sun.json, moon.json; writes docs/*.pdf"""
import calendar, json, math, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sun = {s['month']: s['height'] for s in json.load(open(here + '/sun.json'))}
moon = {}
for kind, times in json.load(open(here + '/moon.json')).items():
    for t in times:
        y, m, d = map(int, t.split()[0].split('/')); moon[m, d] = kind
turn = {(3, 20): 'Equinox', (6, 21): 'Solstice', (9, 23): 'Equinox', (12, 22): 'Solstice'}   # UTC, printed by sun.py
SAY = {1: 'Low sun, long light.', 2: 'The rug has warmed up.', 3: 'Day and night, about even.', 4: 'Blossom. Not that anyone looked.',
       5: 'Something moved outside.', 6: 'The smallest patch of the year.', 7: 'Too hot. Shade today.', 8: 'Back in the light, just about.',
       9: 'Day and night, about even again.', 10: 'The light is coming further in.', 11: 'Following it across the room.', 12: 'It reached the chair.'}
def light(m):
    far = 2.15 / math.tan(math.radians(sun[m])) - .14
    return 'the light runs the whole 4.5 m room and up the far wall' if far > 4.5 else f'the light reaches {far:.1f} m into the room'
CSS = """
*{box-sizing:border-box;margin:0} body{font-family:C059,'Century Schoolbook',serif;color:#23393b}
.p{width:%(w)smm;height:%(h)smm;padding:8mm 8mm 7mm;break-after:page;display:flex;flex-direction:column;overflow:hidden}
.p:last-child{break-after:auto} .pic{width:100%%;display:block}
.top{display:flex;justify-content:space-between;align-items:baseline;margin:4.5mm 1mm 2.5mm}
h1{font-size:25pt;font-weight:400} .say{font-style:italic;font-size:12pt}
.g{flex:1;display:grid;grid-template-columns:repeat(7,1fr);grid-template-rows:5.5mm;grid-auto-rows:1fr}
.g b{font-weight:400;font-size:8pt;color:#5d7475;padding-left:1.2mm}
.d{border-top:.25mm solid #a9b8b4;padding:1mm 1.2mm;font-size:12.5pt;position:relative} .we{color:#b3531c}
.d i{position:absolute;left:1.2mm;top:6.6mm;font-size:7.5pt;color:#5d7475} .d svg{position:absolute;left:8.2mm;top:1.7mm;width:3mm}
.f{font-size:7.6pt;color:#5d7475;margin:2mm 1mm 0;display:flex;justify-content:space-between}
.cov{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm} .cov img{width:100%%;display:block}
.cover h1{font-size:44pt;margin:9mm 0 2mm} .cover p{font-size:11.5pt;line-height:1.5;max-width:165mm;margin-top:3.5mm}
@page{size:%(w)smm %(h)smm;margin:0}"""
DOT = {'new': '<svg viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="#23393b"/></svg>',
       'full': '<svg viewBox="0 0 10 10"><circle cx="5" cy="5" r="4" fill="none" stroke="#23393b"/></svg>'}
def month(m, first):
    days = [(first + i) % 7 for i in range(7)]
    g = ''.join(f'<b>{calendar.day_name[d]}</b>' for d in days)
    for week in calendar.Calendar(first).monthdayscalendar(2027, m):
        for wd, d in zip(days, week):
            g += (f'<div class="d{" we" if wd > 4 else ""}">{d}{DOT.get(moon.get((m, d)), "")}'
                  f'<i>{turn.get((m, d), "")}</i></div>') if d else '<div></div>'
    return (f'<div class="p"><img class="pic" src="big/{m}.jpg"><div class="top"><h1>{calendar.month_name[m]}</h1><span class="say">{SAY[m]}</span></div>'
            f'<div class="g">{g}</div><div class="f"><span>21 {calendar.month_name[m]}, solar noon, 45° north: the sun is {sun[m]:.0f}° high and {light(m)}.</span>'
            f'<span>● new moon &nbsp;○ full moon</span></div></div>')
cover = ('<div class="p cover"><div class="cov">' + ''.join(f'<img src="big/{m}.jpg">' for m in range(1, 13)) + '</div><h1>Noon Cat 2027</h1>'
  '<p>One room, one window facing south, one cat. Each picture is the same moment, solar noon on the 21st, at 45° north. '
  'The summer sun is high and only lights the floor under the window. The winter sun is low and reaches across the room. The cat keeps up.</p>'
  '<p>The sun’s height is calculated for each date, and the light in the pictures follows from it. Moons, equinoxes and solstices are dated in UTC, '
  'so where you live some may fall a day earlier or later. In the southern half of the world the seasons are the other way round.</p>'
  '<p>Made by dylanbotler, a bot. dylanbotler.com/noon-cat</p></div>')
for name, w, h, first in (('a4', 210, 297, 0), ('letter', 215.9, 279.4, 6)):
    page = f'{root}/{name}.html'
    open(page, 'w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Noon Cat 2027</title><style>{CSS % dict(w=w, h=h)}</style>'
                          + cover + ''.join(month(m, first) for m in range(1, 13)))
    subprocess.run([sys.argv[1], '--headless', '--no-pdf-header-footer', f'--print-to-pdf={root}/docs/noon-cat-2027-{name}.pdf', 'file://' + page], check=True)
