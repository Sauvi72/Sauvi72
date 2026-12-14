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
for i,d in enumerate(dates):
    week,day=divmod(i,7)
    x,y=520+week*31-day*26,105+week*11+day*14
    n=days[d.isoformat()]
    h=2+round(63*(n/max(1,max(days.values(),default=0)))**0.65)
    parts.append(f'<g><title>{d}: {n} commits</title>')
    for points,color in [(f'{x-25},{y-h+13} {x+5},{y-h+23} {x+5},{y+23} {x-25},{y+13}','#388963'),(f'{x+5},{y-h+23} {x+30},{y-h+10} {x+30},{y+10} {x+5},{y+23}','#266048'),(f'{x},{y-h} {x+30},{y-h+10} {x+5},{y-h+23} {x-25},{y-h+13}','#97eda9' if n else '#33464d')]:
        parts.append(f'<polygon points="{points}" fill="{color}" stroke="#16292b" stroke-width="1"/>')
    parts.append('</g>')
label(520,352,15,'Each tile is one day · Taller towers mean more commits','#c4d9d3')
Path('assets/activity.svg').write_text(''.join(parts)+'</g></svg>')
rows=['# Daily public commits','',f'GitHub-attributed commits by UTC date, through {today}.','','| Date | Day | Commits |','|---|---|---:|']
rows.extend(f'| {d} | {d:%A} | {days[d.isoformat()]} |' for d in reversed(dates))
Path('activity.md').write_text('\n'.join(rows)+'\n')
