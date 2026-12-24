"""Draw public GitHub activity using the REST and GraphQL APIs.

Use --placeholder for an offline preview without metrics.
"""
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import sys
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1] / 'assets'
USER = os.getenv('PROFILE_USER', 'sw-8189')
TOKEN = os.getenv('GITHUB_TOKEN', '')
INK = '#f0f6ff'
MUTED = '#abbfdc'
ACCENTS = ('#8cece8', '#98d9ff', '#c3bbff', '#91fbd8')
RULE = '#28405f'
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
  }
}
"""


def request(url, payload=None):
    headers = {
        'Accept': 'application/vnd.github+json',
        'User-Agent': 'profile-dashboard',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    if TOKEN:
        headers['Authorization'] = 'Bearer ' + TOKEN
    if payload:
        headers['Content-Type'] = 'application/json'
    body = json.dumps(payload).encode() if payload else None
    with urlopen(Request(url, data=body, headers=headers), timeout=35) as response:
        return json.load(response)


def collect():
    profile = request(f'https://api.github.com/users/{USER}')
    stars = 0
    page = 1
    while True:
        repos = request(f'https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner')
        stars += sum(repo['stargazers_count'] for repo in repos if not repo['fork'])
        if len(repos) < 100:
            break
        page += 1

    calendar = None
    try:
        result = request('https://api.github.com/graphql', {'query': QUERY, 'variables': {'login': USER}})
        if result.get('errors'):
            raise RuntimeError('GraphQL returned errors')
        calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
    except Exception as error:
        print(f'Calendar unavailable: {error}', file=sys.stderr)
    return {'repos': profile['public_repos'], 'stars': stars, 'followers': profile['followers'], 'calendar': calendar}


def label(x, y, value, size, *, color=INK, weight=400, anchor='start', mono=False):
    family = ' font-family="Consolas, monospace"' if mono else ''
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}"{family}>{escape(str(value))}</text>'
    )


def draw_calendar(weeks):
    # The front of the relief is the last weekday. Render each row from back to front.
    days = [(day['weekday'], week, day) for week, record in enumerate(weeks) for day in record['contributionDays']]
    if not days:
        return []
    pitch = min(18, 747 / len(weeks))
    peak = max(max(day['contributionCount'] for _, _, day in days), 1)
    start_x = (840 - len(weeks) * pitch - 20) / 2
    art = []
    for row, week, day in sorted(days, key=lambda entry: (entry[0], -entry[1])):
        amount = day['contributionCount']
        x = start_x + week * pitch + row * 3.2
        y = 224 - week * .21 + row * 6.8
        width = pitch * .88
        depth_x, depth_y = 2.7, 5.8
        height = 56 * amount / peak
        title = escape(f"{day['date']}: {amount} contributions")
        art.append(f'<g><title>{title}</title>')
        if amount:
            art.append(
                f'<path d="M{x:.2f} {y-height:.2f}l{depth_x} {depth_y}v{height:.2f}'
                f'l-{depth_x} -{depth_y}z" fill="#3386c5"/>'
                f'<path d="M{x+depth_x:.2f} {y+depth_y-height:.2f}l{width:.2f} -.18'
                f'v{height:.2f}l-{width:.2f} .18z" fill="url(#column)"/>'
            )
        top = '#a1ffed' if amount else '#254166'
        art.append(
            f'<path d="M{x:.2f} {y-height:.2f}l{width:.2f} -.18 {depth_x} {depth_y} '
            f'-{width:.2f} .18z" fill="{top}"/></g>'
        )
    return art


def render(data):
    calendar = data.get('calendar')
    chart = draw_calendar(calendar['weeks']) if calendar else []
    height = 335 if chart else 176
    art = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" '
        'role="img" aria-labelledby="title desc" font-family="Helvetica Neue, Helvetica, Arial, sans-serif">',
        '<title id="title">GitHub activity</title>',
        '<desc id="desc">Public repositories, stars earned on non-fork repositories, followers, and contributions. '
        'Taller columns represent more contributions on that day.</desc>',
        '<defs><linearGradient id="night" x2="1" y2=".7">'
        '<stop stop-color="#070f24"/><stop offset=".55" stop-color="#102444"/>'
        '<stop offset="1" stop-color="#141533"/></linearGradient>'
        '<linearGradient id="column" x2=".18" y2="1">'
        '<stop stop-color="#73e9f3"/><stop offset="1" stop-color="#5272e6"/>'
        '</linearGradient></defs>',
        f'<rect width="840" height="{height}" rx="16" fill="url(#night)"/>',
    ]
    metrics = [
        ('Public repos', data.get('repos')),
        ('Stars earned', data.get('stars')),
        ('Followers', data.get('followers')),
        ('Contributions', calendar['totalContributions'] if calendar else None),
    ]
    for index, (name, count) in enumerate(metrics):
        x = 26 + index * 201
        if index:
            art.append(f'<path d="M{x-13} 21v66" stroke="{RULE}"/>')
        value = '—' if count is None else f'{count:,}'
        size = min(54, 262 // max(1, len(value)))
        art.append(label(x, 60, value, size, color=ACCENTS[index], weight=600))
        art.append(label(x + 1, 87, name, 21, color=MUTED))
    art.append(f'<path d="M26 111h788" stroke="{RULE}"/>')

    if chart:
        art.append(label(26, 146, 'Daily contributions', 25, weight=600))
        art.extend(chart)
        dates = [day['date'] for week in calendar['weeks'] for day in week['contributionDays']]
        first, last = [datetime.fromisoformat(s).strftime('%b %Y') for s in (min(dates), max(dates))]
        art.append(label(814, 145, f'{first} – {last}', 18, color=MUTED, anchor='end', mono=True))
        art.append(f'<path d="M26 289h788" stroke="{RULE}"/>')
        art.append(label(26, 316, 'Height = daily count', 17, color=MUTED, mono=True))
    else:
        art.append(label(26, 149, 'Calendar unavailable', 23, weight=500))
    stamp = data.get('updated', 'Awaiting first sync')
    art.append(label(814, height - 19 if chart else 149, stamp, 17, color=MUTED, anchor='end', mono=True))
    art.append('</svg>')
    return '\n'.join(art) + '\n'


if __name__ == '__main__':
    if '--placeholder' in sys.argv:
        snapshot = {}
    else:
        snapshot = collect()
        snapshot['updated'] = 'Updated ' + datetime.now(timezone.utc).strftime('%Y-%m-%d UTC')
    (ROOT / 'analytics.svg').write_text(render(snapshot), encoding='utf-8')
