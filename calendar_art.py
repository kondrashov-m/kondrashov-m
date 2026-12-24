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
for theme,bg,fg,muted,base,bar,accent in [('light','#edf6fb','#102e47','#385c72','#cadae5','#1681ac','#b65323'),('dark','#101f30','#effaff','#a5c9df','#293c4f','#6ac9ea','#ffbf80')]:
    s=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 142" width="1000" height="142">
    <rect width="1000" height="142" fill="{bg}" rx="15"/>
    <g font-family="DejaVu Sans,Arial,sans-serif">
    <text x="28" y="44" font-size="24" font-weight="700" fill="{fg}">Дней с активностью · {sum(weeks)}</text>
    <text x="29" y="78" font-size="18" fill="{muted}">{sum(v>0 for v in weeks)} из 52 недель</text>
    <text x="29" y="112" font-size="16" fill="{muted}">{start:%d.%m.%Y} — {end:%d.%m.%Y}</text>"""
    for i,v in enumerate(weeks):
        x=368+i*11.6
        s+=f'<rect x="{x:.1f}" y="28" width="8" height="86" rx="4" fill="{base}"/>'
        if v:
            h=12*v
            s+=f'<rect x="{x:.1f}" y="{114-h}" width="8" height="{h}" rx="4" fill="{accent if v==max(weeks) else bar}"/>'
    Path('art/activity-'+theme+'.svg').write_text(s+'</g></svg>',encoding='utf8')
