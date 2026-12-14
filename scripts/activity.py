"""Render thirteen weeks of public commit contributions attributed by GitHub."""
from datetime import datetime, timezone, timedelta
from collections import Counter
from pathlib import Path
import json
import subprocess

today = datetime.now(timezone.utc).date()
start = today - timedelta(days=84 + (today.weekday()+1)%7)
query = """query($start:DateTime!){user(login:"Sauvi72"){contributionsCollection(from:$start){
commitContributionsByRepository(maxRepositories:100){repository{isPrivate}
contributions(first:100){nodes{occurredAt commitCount}}}}}}"""
data = json.loads(subprocess.check_output([
    'gh','api','graphql','-f','query='+query,'-f','start='+start.isoformat()+'T00:00:00Z']))
days = Counter()
for repo in data['data']['user']['contributionsCollection']['commitContributionsByRepository']:
    if not repo['repository']['isPrivate']:
        for item in repo['contributions']['nodes']:
            days[item['occurredAt'][:10]] += item['commitCount']
dates = [start+timedelta(days=i) for i in range((today-start).days+1)]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 386"><rect width="960" height="386" rx="16" fill="#101c25"/><g font-family="system-ui,sans-serif" fill="#edf7f1">']
def label(x,y,size,value,color):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')
label(32,41,17,'SAURAV KUMAR   /   @SAUVI72','#a8e0bf')
label(32,93,38,'Commit activity','#ffffff')
label(32,149,45,str(sum(days.values())),'#98f0b0')
label(32,174,18,'public commits','#cfdbdf')
label(32,222,31,str(sum(days[d.isoformat()]>0 for d in dates)),'#eff8fa')
label(32,248,18,'active days','#cfdbdf')
label(32,348,16,f'{start:%d %b} – {today:%d %b %Y} · UTC','#b9cbd1')
towers = []
for i,d in enumerate(dates):
    week,day=divmod(i,7)
    x,y=520+week*31-day*26,105+week*11+day*14
    n=days[d.isoformat()]
    h=2+round(63*(n/max(1,max(days.values(),default=0)))**0.65)
    towers.append((x+2, y-h+11, n))
    parts.append(f'<g><title>{d}: {n} commits</title>')
    for points,color in [(f'{x-25},{y-h+13} {x+5},{y-h+23} {x+5},{y+23} {x-25},{y+13}','#388963'),(f'{x+5},{y-h+23} {x+30},{y-h+10} {x+30},{y+10} {x+5},{y+23}','#266048'),(f'{x},{y-h} {x+30},{y-h+10} {x+5},{y-h+23} {x-25},{y-h+13}','#97eda9' if n else '#33464d')]:
        parts.append(f'<polygon points="{points}" fill="{color}" stroke="#16292b" stroke-width="1"/>')
    parts.append('</g>')
# Visit raised tiles from left to right, then hop back along the same route.
stops = sorted(t for t in towers if t[2]) or sorted(towers)
stops = [stops[round(i*(len(stops)-1)/5)] for i in range(6)]
route = stops + stops[-2:0:-1]
poses = []
for i, (x, y, _) in enumerate(route):
    nx, ny, _ = route[(i+1) % len(route)]
    direction = 1 if nx >= x else -1
    incoming = 1 if x >= route[i-1][0] else -1
    for tick in range(19):
        # The paws stay planted through the turn and preparatory crouch.
        t = max(0, (tick-7)/11)
        turn = min(1, max(0, (tick-2)/3))
        facing = incoming + (direction-incoming)*turn
        arc = 4*t*(1-t)
        lift = arc*(15 + abs(nx-x)*0.16 + abs(ny-y)*0.5)
        px, py = x+(nx-x)*t, y+(ny-y)*t-lift
        crouch = {1:0.14, 2:0.09, 5:0.04, 6:0.12, 7:0.18}.get(tick, 0)
        pitch = arc*(2*t-1)*25
        poses.append(f'translate({px:.1f}px,{py:.1f}px) scaleX({facing:.3f}) '
                     f'rotate({pitch:.1f}deg) scale({1+crouch*.4+arc*.06:.3f},{1-crouch:.3f})')
poses.append(poses[0])
keys = ''.join(f'{100*i/(len(poses)-1):.3f}%{{transform:{pose}}}' for i,pose in enumerate(poses))
parts.append('<style>@keyframes hop{' + keys + '}.hamster{transform:' + poses[0] +
             ';animation:hop 9s linear infinite}@media(prefers-reduced-motion:reduce){.hamster{animation:none}}</style>')
parts.append(f'<g class="hamster" transform="translate({route[0][0]} {route[0][1]})"><g transform="scale(1.55)">')
parts.append('''<title>A little golden hamster hopping across the calendar</title>
<defs><radialGradient id="fur" cx="36%" cy="28%" r="80%"><stop stop-color="#ffe1af"/><stop offset=".55" stop-color="#eab16b"/><stop offset="1" stop-color="#b67d4d"/></radialGradient></defs>
<g stroke="#523729" stroke-width="1.1">
<ellipse cx="-12" cy="-7" rx="3" ry="2.6" fill="#ffdcad"/>
<ellipse cx="-1" cy="-9" rx="12" ry="9" fill="url(#fur)"/>
<circle cx="1" cy="-17" r="3.8" fill="#edb773"/>
<circle cx="9" cy="-16" r="3.3" fill="#edb773"/>
<path d="M-3 -10 Q-4 -18 5 -18 Q13 -18 14 -10 Q18 -5 11 -3 Q0 0 -3 -10Z" fill="#ffd699"/>
</g><circle cx="1" cy="-17.5" r="1.9" fill="#efa69a"/>
<ellipse cx="6" cy="-7" rx="6" ry="4" fill="#fff0cc"/>
<circle cx="9" cy="-12" r="1.8" fill="#312925"/><circle cx="9.5" cy="-12.6" r=".6" fill="white"/>
<path d="M12 -7l6 -1m-6 2 6 1" fill="none" stroke="#a68264" stroke-width=".65"/><circle cx="14" cy="-9" r="1.3" fill="#694037"/><ellipse cx="4" cy="-9" rx="2" ry="1" fill="#efaca0"/>
<g fill="#ffcbac" stroke="#694b3b" stroke-width=".8"><ellipse cx="-6" cy="-1.5" rx="3" ry="1.5"/><ellipse cx="6" cy="-1.5" rx="2.7" ry="1.5"/></g></g></g>''')
label(520,352,15,'Each tile is one day · Taller towers mean more commits','#c4d9d3')
Path('assets/hamster-calendar.svg').write_text(''.join(parts)+'</g></svg>')
rows=['# Daily public commits','',f'GitHub-attributed commits by UTC date, through {today}.','','| Date | Day | Commits |','|---|---|---:|']
rows.extend(f'| {d} | {d:%A} | {days[d.isoformat()]} |' for d in reversed(dates))
Path('activity.md').write_text('\n'.join(rows)+'\n')
