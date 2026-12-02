"""Generate the activity dashboard from public GitHub API data.
Run locally with python scripts/update_analytics.py --placeholder for an empty dashboard.
Set GITHUB_TOKEN to a token permitted to query public GraphQL data for the calendar.
"""
from pathlib import Path
from html import escape
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import json, os, sys
ROOT=Path(__file__).resolve().parents[1]/'assets'
USER=os.getenv('PROFILE_USER','sw-8189')
TOKEN=os.getenv('GITHUB_TOKEN','')
def request(url, payload=None):
    headers={'Accept':'application/vnd.github+json','User-Agent':'profile-dashboard','X-GitHub-Api-Version':'2022-11-28'}
    if TOKEN: headers['Authorization']='Bearer '+TOKEN
    if payload: headers['Content-Type']='application/json'
    req=Request(url,data=json.dumps(payload).encode() if payload else None,headers=headers)
    with urlopen(req,timeout=35) as resp: return json.load(resp)
def collect():
    profile=request(f'https://api.github.com/users/{USER}')
    repos=[]; page=1
    while True:
        data=request(f'https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner')
        repos.extend(data)
        if len(data)<100: break
        page+=1
    data={'repos':profile['public_repos'],'stars':sum(r['stargazers_count'] for r in repos if not r['fork']),'followers':profile['followers'],'calendar':None}
    try:
        result=request('https://api.github.com/graphql',{'query':'''query($login:String!){ user(login:$login){ contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount weekday } } } } } }''','variables':{'login':USER}})
        if result.get('errors'): raise RuntimeError('GraphQL returned errors')
        data['calendar']=result['data']['user']['contributionsCollection']['contributionCalendar']
    except Exception as e:
        print(f'Calendar unavailable: {e}',file=sys.stderr)
    return data

def render(d):
    # Native SVG only; no third-party image services.
    def t(x,y,s,sz=16,c='#e8f3ff',weight=400,extra=''):
        return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'
    b='''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="330" viewBox="0 0 1000 330" font-family="Arial, Helvetica, sans-serif"><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#11213a"/><stop offset="1" stop-color="#10132c"/></linearGradient><linearGradient id="edge" x2="1" y2="1"><stop stop-color="#64e9ff"/><stop offset="1" stop-color="#a278ff"/></linearGradient><pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" stroke="#5689d1" stroke-opacity=".1" fill="none"/></pattern></defs><rect x="1" y="1" width="998" height="328" rx="19" fill="url(#bg)" stroke="url(#edge)"/><rect x="2" y="2" width="996" height="326" rx="18" fill="url(#grid)"/><path d="M20 2H385L370 5H20Z" fill="#64e9ff"/><path d="M24 44H976" stroke="#64e9ff" opacity=".25"/>'''
    b+=t(24,31,'05 / GITHUB ANALYTICS',17,'#64e9ff',700,'letter-spacing="2"')+t(975,31,'PUBLIC ACTIVITY',12,'#a5b9d8',600,'text-anchor="end" letter-spacing="1.4"')
    cal=d.get('calendar')
    metrics=[('PUBLIC REPOS',d.get('repos','—')),('STARS EARNED',d.get('stars','—')),('FOLLOWERS',d.get('followers','—')),('CONTRIBUTIONS',cal['totalContributions'] if cal else '—')]
    for i,(label,val) in enumerate(metrics):
        x=24+i*241
        b+=f'<rect x="{x}" y="58" width="229" height="63" rx="9" fill="#0b182d" stroke="#334b73"/>'+t(x+13,77,label,11,'#a5b9d8',700,'letter-spacing="1"')+t(x+13,108,val,29,'#64e9ff' if i%2==0 else '#b696ff',700)
    b+=t(24,147,'3D CONTRIBUTION LANDSCAPE',14,'#e8f3ff',700,'letter-spacing="1"')
    if cal:
        weeks=cal['weeks']; maxn=max([day['contributionCount'] for week in weeks for day in week['contributionDays']]+[1]); n=len(weeks)
        # Axonometric chart with one prism per day. Back-to-front ordering.
        sx=min(15,800/max(n,1)); sy=4; ww=sx-1.6
        for weeki,week in enumerate(weeks):
            for day in week['contributionDays']:
                wd=day['weekday']; count=day['contributionCount']; x=47+weeki*sx+wd*4; y=250+wd*7
                h=3+63*(count/maxn)**.55 if count else 1.5
                color='#23526c' if count==0 else '#33a7c7' if count/maxn<.2 else '#5ce1fc' if count/maxn<.65 else '#b696ff'
                b+=f'<g><title>{escape(day["date"])}: {count} contributions</title><path d="M{x:.1f} {y-h:.1f}l{ww:.1f} 0 3 -3 -{ww:.1f} 0Z" fill="{color}"/><path d="M{x:.1f} {y-h:.1f}v{h:.1f}h{ww:.1f}v-{h:.1f}Z" fill="{color}" fill-opacity=".66"/><path d="M{x+ww:.1f} {y-h:.1f}l3 -3v{h:.1f}l-3 3Z" fill="{color}" fill-opacity=".37"/></g>'
        b+=t(24,310,'Each prism = one day · height = contribution count',12,'#a5b9d8')
    else:
        b+='<rect x="24" y="163" width="952" height="122" rx="12" fill="#091524" stroke="#30446e" stroke-dasharray="5 5"/>'+t(500,217,'Contribution calendar pending',22,'#a5b9d8',600,'text-anchor="middle"')+t(500,242,'Run the profile analytics workflow to load real data.',14,'#a5b9d8',400,'text-anchor="middle"')
    stamp=d.get('updated','Waiting for first sync')
    b+=t(976,310,stamp,11,'#a5b9d8',400,'text-anchor="end"')+'</svg>'
    return b
if __name__=='__main__':
    if '--placeholder' in sys.argv: d={}
    else:
        d=collect(); d['updated']='Updated '+datetime.now(timezone.utc).strftime('%Y-%m-%d UTC')
    p=ROOT/'analytics.svg'; p.write_text(render(d),encoding='utf-8')
