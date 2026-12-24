from datetime import date,timedelta
from html.parser import HTMLParser
from pathlib import Path
import json,sys,urllib.request
class Calendar(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a:
            days[a['data-date']]=int(a['data-level'])
days={}
if len(sys.argv)>1:
    days=dict(json.loads(Path(sys.argv[1]).read_text()))
else:
    req=urllib.request.Request('https://github.com/users/kondrashov-m/contributions',headers={'User-Agent':'kondrashov-m-profile'})
    Calendar().feed(urllib.request.urlopen(req,timeout=25).read().decode())
if len(days)<364 or not set(days.values())<=set(range(5)):
    raise ValueError('Incomplete calendar')
end=date.fromisoformat(max(days))
start=end-timedelta(days=363)
values=[days[str(start+timedelta(days=i))] for i in range(364)]
weeks=[sum(v>0 for v in values[i:i+7]) for i in range(0,364,7)]

bars=[]
for i,count in enumerate(weeks):
    a=start+timedelta(days=i*7)
    b=a+timedelta(days=6)
    tip=f'{a:%d.%m.%Y} — {b:%d.%m.%Y} · дней с активностью: {count}'
    name=str(count)+('-peak' if count and count==max(weeks) else '')
    link=f'https://github.com/kondrashov-m?tab=overview&amp;from={a}&amp;to={b}#contribution-activity'
    bars.append(f'<a href="{link}" title="{tip}"><img src="art/weeks/{name}.png" width="1.9%" alt="{count}" title="{tip}"></a>')
block=f"""<table>
<tr>
<td width="33%" valign="middle">
<strong>Дней с активностью · {sum(weeks)}</strong><br>
{sum(bool(v) for v in weeks)} из 52 недель<br>
<sub>{start:%d.%m.%Y} — {end:%d.%m.%Y}</sub>
</td>
<td width="67%" valign="middle">{''.join(bars)}</td>
</tr>
</table>"""
p=Path('README.md')
text=p.read_text(encoding='utf8')
left='<!-- activity:start -->'
right='<!-- activity:end -->'
if text.count(left)!=1 or text.count(right)!=1:
    raise ValueError('Missing activity markers')
p.write_bytes((text.split(left)[0]+left+'\n'+block+'\n'+right+text.split(right)[1]).encode())
