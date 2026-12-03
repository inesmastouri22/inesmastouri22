"""
Draws the Activity and Repositories cards for the GitHub profile README,
in the style of inesmastouri.netlify.app. Runs every day in the workflow.

  python scripts/profile_cards.py            -> reads live data from GitHub (needs GH_TOKEN)
  python scripts/profile_cards.py --demo     -> uses sample data, for testing
"""
import datetime as dt, json, math, os, re, sys, urllib.request

USER = os.environ.get('GH_USER', 'inesmastouri22')
MAX_REPOS = 6
SERIF = "'EB Garamond',Garamond,Georgia,'Times New Roman',serif"
SANS = "'Hanken Grotesk','Segoe UI','Helvetica Neue',Arial,sans-serif"

PAL = {
    'dark': dict(bg='#0a0b0c', raised='#141517', text='#ececea', muted='#9a9da2', accent='#6aa9e8', alert='#e0a35c',
                 line='rgba(236,236,234,.11)', pipe='#6b737c', pipeD='#4d545c',
                 levels=['#1c1f23', '#1d3550', '#2c5f94', '#4a86c8', '#8cc0f0'], river='#3f6782', river2='#355a73'),
    'light': dict(bg='#f5f5f4', raised='#ffffff', text='#141516', muted='#5d6064', accent='#1d5fa8', alert='#b56d1f',
                  line='rgba(20,21,22,.12)', pipe='#aab2bb', pipeD='#7e8893',
                  levels=['#e8eaec', '#c6dbf0', '#8fbbe6', '#4f8fd0', '#1d5fa8'], river='#93b8d2', river2='#6f9bbd'),
}
# colours of the small Innsbruck drawings (same values as the website)
ILL = {
    'light': {'mount': '#bcc5cf', 'mount2': '#a3aebb', 'snow': '#ffffff', 'hill': '#c6d1bf', 'hill2': '#a9baa2', 'tree': '#7f9a7c',
              'river': '#93b8d2', 'river2': '#6f9bbd', 'roof': '#a5573f', 'gold': '#c9a227', 'dome': '#5f8a77', 'wall': '#ece1c9',
              'ground': '#e7eaed', 'pipe': '#aab2bb', 'pipeD': '#7e8893', 'metal': '#d3d9df', 'ink': '#4a5058', 'car': '#7c2333'},
    'dark': {'mount': '#59626d', 'mount2': '#4a535e', 'snow': '#b9c0c8', 'hill': '#4e5a4b', 'hill2': '#414d3f', 'tree': '#3d5040',
             'river': '#3f6782', 'river2': '#355a73', 'roof': '#8a4a37', 'gold': '#a8891f', 'dome': '#4b6f60', 'wall': '#8d8574',
             'ground': '#25282c', 'pipe': '#6b737c', 'pipeD': '#4d545c', 'metal': '#7c848c', 'ink': '#b8bec5', 'car': '#8e3443'},
}
VIG = {
"tower": "<path d=\"M0,78 C60,72 140,74 200,70 L200,90 L0,90Z\" fill=\"var(--i-ground)\"/>\n      <rect x=\"44\" y=\"30\" width=\"10\" height=\"48\" fill=\"var(--i-metal)\" stroke=\"var(--i-pipeD)\"/><path d=\"M28,26 Q49,8 70,26 L57,36 L41,36Z\" fill=\"var(--i-metal)\" stroke=\"var(--i-pipeD)\"/>\n      <path d=\"M49,78 V84 H120 V66 H160\" fill=\"none\" stroke=\"var(--i-pipeD)\" stroke-width=\"7\" stroke-linejoin=\"round\"/><path d=\"M49,78 V84 H120 V66 H160\" fill=\"none\" stroke=\"var(--i-pipe)\" stroke-width=\"4\" stroke-linejoin=\"round\"/>\n      <path class=\"pflow\" d=\"M49,78 V84 H120 V66 H160\" fill=\"none\" stroke=\"var(--accent)\" stroke-width=\"2\"/>\n      <ellipse cx=\"176\" cy=\"66\" rx=\"20\" ry=\"6\" fill=\"var(--i-river)\" stroke=\"var(--i-pipeD)\"/>",
"cable": "<path d=\"M0,90 L0,62 L40,30 L70,52 L110,14 L150,48 L200,40 L200,90Z\" fill=\"var(--i-mount)\"/>\n      <path d=\"M110,14 L119,22 L113,24 L108,20 L101,23 Z M40,30 L47,36 L42,37 L37,35 L33,36Z\" fill=\"var(--i-snow)\"/>\n      <path d=\"M0,90 L0,74 C50,62 110,72 200,64 L200,90Z\" fill=\"var(--i-land)\"/>\n      <path id=\"vc\" d=\"M8,70 L110,16\" stroke=\"var(--i-ink)\" stroke-width=\"1\" fill=\"none\"/>\n      <g><animateMotion dur=\"10s\" repeatCount=\"indefinite\" path=\"M8,70 L110,16\" keyPoints=\"0;1;0\" keyTimes=\"0;.5;1\" calcMode=\"linear\"/><line x1=\"0\" y1=\"0\" x2=\"0\" y2=\"6\" stroke=\"var(--i-ink)\"/><rect x=\"-6\" y=\"6\" width=\"12\" height=\"12\" rx=\"3\" fill=\"var(--i-car)\"/><rect x=\"-4\" y=\"8\" width=\"8\" height=\"4\" fill=\"#d7e6f1\"/></g>",
"town": "<path d=\"M0,64 L200,64 L200,68 L0,68Z\" fill=\"var(--i-land2)\"/>\n      <rect x=\"18\" y=\"34\" width=\"26\" height=\"30\" fill=\"var(--i-wall)\"/><path d=\"M16,34 L31,24 L46,34Z\" fill=\"var(--i-roof)\"/>\n      <rect x=\"48\" y=\"22\" width=\"26\" height=\"42\" fill=\"var(--i-wall)\"/><path d=\"M46,22 L61,10 L76,22Z\" fill=\"var(--i-roof)\"/><rect x=\"55\" y=\"28\" width=\"12\" height=\"16\" fill=\"var(--i-gold)\"/>\n      <rect x=\"80\" y=\"12\" width=\"12\" height=\"52\" fill=\"var(--i-wall)\"/><ellipse cx=\"86\" cy=\"11\" rx=\"7\" ry=\"8\" fill=\"var(--i-dome)\"/><path d=\"M86,4 V-4\" stroke=\"var(--i-ink)\"/>\n      <rect x=\"96\" y=\"36\" width=\"40\" height=\"28\" fill=\"var(--i-wall)\"/><ellipse cx=\"116\" cy=\"34\" rx=\"14\" ry=\"12\" fill=\"var(--i-dome)\"/>\n      <rect x=\"140\" y=\"38\" width=\"22\" height=\"26\" fill=\"#d4ab9b\"/><path d=\"M138,38 L151,28 L164,38Z\" fill=\"var(--i-roof)\"/>\n      <rect x=\"166\" y=\"42\" width=\"20\" height=\"22\" fill=\"#bccab3\"/><path d=\"M164,42 L176,33 L188,42Z\" fill=\"var(--i-roof)\"/>\n      <path d=\"M0,74 C60,68 140,78 200,72 L200,84 C140,90 60,80 0,86Z\" fill=\"var(--i-river)\"/><path class=\"flow\" d=\"M0,80 C60,74 140,84 200,78\" stroke=\"#fff\" stroke-width=\"1.6\" fill=\"none\" opacity=\".8\"/>",
"plant": "<path d=\"M0,74 C60,70 140,72 200,66 L200,90 L0,90Z\" fill=\"var(--i-ground)\"/>\n      <rect x=\"22\" y=\"40\" width=\"30\" height=\"34\" rx=\"4\" fill=\"var(--i-metal)\" stroke=\"var(--i-pipeD)\"/><ellipse cx=\"37\" cy=\"40\" rx=\"15\" ry=\"4\" fill=\"var(--i-river)\" stroke=\"var(--i-pipeD)\"/>\n      <path d=\"M52,62 H96 V48 H124\" fill=\"none\" stroke=\"var(--i-pipeD)\" stroke-width=\"7\" stroke-linejoin=\"round\"/><path d=\"M52,62 H96 V48 H124\" fill=\"none\" stroke=\"var(--i-pipe)\" stroke-width=\"4\" stroke-linejoin=\"round\"/>\n      <path class=\"pflow\" d=\"M52,62 H96 V48 H124\" fill=\"none\" stroke=\"var(--accent)\" stroke-width=\"2\"/>\n      <ellipse cx=\"156\" cy=\"56\" rx=\"34\" ry=\"9\" fill=\"var(--i-river)\" stroke=\"var(--i-pipeD)\"/><ellipse cx=\"156\" cy=\"56\" rx=\"22\" ry=\"5\" fill=\"none\" stroke=\"#fff\" opacity=\".7\"/>\n      <line x1=\"156\" y1=\"56\" x2=\"180\" y2=\"56\" stroke=\"var(--i-pipeD)\" stroke-width=\"1.5\"><animateTransform attributeName=\"transform\" type=\"rotate\" from=\"0 156 56\" to=\"360 156 56\" dur=\"12s\" repeatCount=\"indefinite\"/></line>",
"hike": "<path d=\"M0,90 L0,60 L46,34 L80,52 L124,12 L168,46 L200,38 L200,90Z\" fill=\"var(--i-mount)\"/>\n      <path d=\"M124,12 L134,21 L127,23 L121,19 L114,22Z M46,34 L53,40 L48,41 L43,39 L39,40Z\" fill=\"var(--i-snow)\"/>\n      <path d=\"M124,12 V2 M120,5 H128\" stroke=\"var(--i-ink)\" stroke-width=\"1.4\" stroke-linecap=\"round\"/>\n      <path d=\"M0,90 L0,72 C60,64 120,74 200,66 L200,90Z\" fill=\"var(--i-land)\"/>\n      <path d=\"M36,74 L60,64 L52,52 L80,44 L72,32 L100,26 L112,18 L122,14\" fill=\"none\" stroke=\"#b08d5a\" stroke-width=\"1.4\" stroke-dasharray=\"2.5 2.5\"/>\n      <g><animateMotion dur=\"14s\" repeatCount=\"indefinite\" path=\"M36,74 L60,64 L52,52 L80,44 L72,32 L100,26 L112,18 L122,14\" keyPoints=\"0;1;1;0;0\" keyTimes=\"0;.45;.5;.95;1\" calcMode=\"linear\"/><circle cx=\"0\" cy=\"-9\" r=\"1.9\" fill=\"#e0b896\"/><path d=\"M0,-7 V-2 M0,-2 L-2,2 M0,-2 L2,2\" stroke=\"#3b4a5a\" stroke-width=\"1.3\" stroke-linecap=\"round\"/><rect x=\"-3.6\" y=\"-7.6\" width=\"2.6\" height=\"4\" rx=\".8\" fill=\"#b23a3a\"/></g>\n      <g transform=\"translate(150,60)\"><rect x=\"2\" y=\"9\" width=\"26\" height=\"12\" fill=\"#a8743f\"/><path d=\"M-3,10 L15,0 L33,10Z\" fill=\"#5d4a3a\"/><rect x=\"6\" y=\"11\" width=\"5\" height=\"4\" fill=\"#e9f1f6\"/><rect x=\"19\" y=\"11\" width=\"5\" height=\"4\" fill=\"#e9f1f6\"/></g>\n      <path d=\"M0,86 C60,82 140,86 200,82\" fill=\"none\" stroke=\"#d8cbb0\" stroke-width=\"3\"/>\n      <g><animateMotion dur=\"9s\" repeatCount=\"indefinite\" path=\"M-20,85 C60,81 140,85 220,81\"/>\n        <circle cx=\"-5\" cy=\"-3\" r=\"3\" fill=\"none\" stroke=\"#2f343a\" stroke-width=\"1\"/><circle cx=\"5\" cy=\"-3\" r=\"3\" fill=\"none\" stroke=\"#2f343a\" stroke-width=\"1\"/>\n        <path d=\"M-5,-3 L-1,-3 L2,-7 L-3,-7 Z M2,-7 L5,-3 M-1,-3 L-3,-8\" fill=\"none\" stroke=\"#1d5fa8\" stroke-width=\"1\"/>\n        <path d=\"M-3,-8 L0,-13\" stroke=\"#c0392b\" stroke-width=\"2\" stroke-linecap=\"round\"/><circle cx=\"1\" cy=\"-14.5\" r=\"1.7\" fill=\"#e0b896\"/></g>",
"post": "<path d=\"M0,90 L0,58 L50,30 L84,50 L130,18 L170,44 L200,36 L200,90Z\" fill=\"var(--i-mount)\"/>\n      <path d=\"M130,18 L140,27 L133,29 L127,25 L120,28Z M50,30 L57,36 L52,37 L47,35 L43,36Z\" fill=\"var(--i-snow)\"/>\n      <path d=\"M0,90 L0,72 C60,62 130,74 200,66 L200,90Z\" fill=\"var(--i-land)\"/>\n      <path d=\"M0,84 C60,78 140,86 200,80\" fill=\"none\" stroke=\"#d8cbb0\" stroke-width=\"3\"/>\n      <rect x=\"88\" y=\"34\" width=\"4\" height=\"46\" fill=\"#7a5a32\"/>\n      <path d=\"M92,38 H124 L131,43 L124,48 H92Z\" fill=\"#a8743f\" stroke=\"#6f4a26\" stroke-width=\".8\"/>\n      <path d=\"M88,52 H58 L51,57 L58,62 H88Z\" fill=\"#a8743f\" stroke=\"#6f4a26\" stroke-width=\".8\"/>\n      <path d=\"M98,43 H118 M62,57 H82\" stroke=\"#f3e6cf\" stroke-width=\"1.4\" stroke-linecap=\"round\"/>\n      <circle cx=\"90\" cy=\"32\" r=\"3\" fill=\"var(--accent)\"><animate attributeName=\"r\" values=\"2.5;3.6;2.5\" dur=\"2.4s\" repeatCount=\"indefinite\"/></circle>",
"bridge": "<path d=\"M0,66 C40,58 70,70 100,66 L100,90 L0,90Z\" fill=\"var(--i-land)\"/><path d=\"M0,72 C60,66 140,78 200,70 L200,86 C140,92 60,82 0,88Z\" fill=\"var(--i-river)\"/>\n      <path class=\"flow\" d=\"M0,79 C60,73 140,85 200,77\" stroke=\"#fff\" stroke-width=\"1.6\" fill=\"none\" opacity=\".8\"/>\n      <path d=\"M40,66 Q100,20 160,66\" fill=\"none\" stroke=\"var(--i-metal)\" stroke-width=\"4\"/><path d=\"M36,66 H164\" stroke=\"var(--i-pipeD)\" stroke-width=\"3\"/>\n      <path d=\"M60,48 V66 M80,38 V66 M100,35 V66 M120,38 V66 M140,48 V66\" stroke=\"var(--i-metal)\" stroke-width=\"1\"/>"
}
VIG_ORDER = ['tower', 'plant', 'cable', 'town', 'hike', 'bridge', 'post']

CSS = """
@keyframes fade{to{opacity:1}}
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:none}}
@keyframes bflow{to{stroke-dashoffset:-84}}
@keyframes bfall{to{stroke-dashoffset:-24}}
@keyframes cardIn{from{opacity:0;transform:translateY(30px) scale(.92) skewY(2deg)}60%{opacity:1}to{opacity:1;transform:none}}
@keyframes ping{0%{r:4;opacity:.7}70%{r:12;opacity:0}100%{r:12;opacity:0}}
.up{opacity:0;transform-box:fill-box;animation:rise 1s cubic-bezier(.2,.8,.2,1) forwards}
.grow{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);animation:grow .9s cubic-bezier(.2,.8,.2,1) forwards}
.flow{stroke-dasharray:16 26;animation:bflow 3.2s linear infinite}
.pflow{stroke-dasharray:3 13;animation:bflow 1.4s linear infinite}
.fall{stroke-dasharray:4 6;animation:bfall .8s linear infinite}
.card{opacity:0;transform-box:fill-box;transform-origin:50% 0;animation:cardIn 1s cubic-bezier(.2,.8,.2,1) forwards}
.ping{animation:ping 2.2s infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.grow{transform:none}.up,.card{opacity:1}}
"""

def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def tw(txt, size):
    """Rough text width for a sans font."""
    w = 0
    for ch in txt:
        w += .32 if ch in 'iljtf.,:;|!\'' else .62 if ch in 'mwMW' else .72 if ch.isupper() else .53
    return w * size

def wrap(txt, size, width, max_lines=2):
    lines, cur = [], ''
    for word in txt.split():
        if tw((cur + ' ' + word).strip(), size) > width and cur:
            lines.append(cur); cur = word
        else:
            cur = (cur + ' ' + word).strip()
    if cur: lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]; lines[-1] = lines[-1].rstrip('.,') + '…'
    return lines

def fmt_date(iso):
    d = dt.datetime.fromisoformat(iso.replace('Z', '+00:00'))
    return f'{d.day} {d.strftime("%b %Y")}'

# ------------------------------------------------------------------ data
QUERY = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount weekday } } } }
    recent: contributionsCollection(from:$from, to:$to) {
      commitContributionsByRepository(maxRepositories:6) { repository { name url } contributions { totalCount } }
    }
    pinnedItems(first:6, types:REPOSITORY) { nodes { ... on Repository { name } } }
    repositories(first:100, ownerAffiliations:OWNER, privacy:PUBLIC, orderBy:{field:PUSHED_AT, direction:DESC}) {
      totalCount
      nodes { name description url stargazerCount forkCount pushedAt isFork
              primaryLanguage { name color } repositoryTopics(first:4) { nodes { topic { name } } } }
    }
  }
}"""

def fetch():
    token = os.environ['GH_TOKEN']
    now = dt.datetime.now(dt.timezone.utc)
    body = json.dumps({'query': QUERY, 'variables': {'login': USER, 'from': (now - dt.timedelta(days=30)).isoformat(), 'to': now.isoformat()}}).encode()
    req = urllib.request.Request('https://api.github.com/graphql', data=body, headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    data = json.load(urllib.request.urlopen(req))
    if 'errors' in data: raise SystemExit(json.dumps(data['errors'], indent=1))
    return data['data']['user']

def demo():
    today = dt.date(2026, 12, 3)
    start = today - dt.timedelta(days=364 + (today.weekday() + 1) % 7)
    busy = {dt.date(2026, 2, 13): 2, dt.date(2026, 11, 2): 9, dt.date(2026, 11, 3): 6, dt.date(2026, 11, 4): 5,
            dt.date(2026, 11, 13): 3, dt.date(2026, 11, 14): 4, dt.date(2026, 12, 2): 8, dt.date(2026, 12, 3): 7}
    weeks, d = [], start
    while d <= today:
        wk = []
        for _ in range(7):
            if d <= today: wk.append({'date': d.isoformat(), 'contributionCount': busy.get(d, 0), 'weekday': (d.weekday() + 1) % 7})
            d += dt.timedelta(days=1)
        weeks.append({'contributionDays': wk})
    names = ['Portfolio', 'XAI', 'Supervised-Learning', 'Data-Science-Projects', 'web-scraping-projects', 'Data-Analysis-Projects', 'AI-Ethics', 'inesmastouri22']
    repos = [{'name': n, 'description': 'Personal portfolio website: explainable AI for water networks, in three languages.' if n == 'Portfolio' else None,
              'url': f'https://github.com/{USER}/{n}', 'stargazerCount': 1 if n == 'XAI' else 0, 'forkCount': 0,
              'pushedAt': f'2026-{11 if i else 12}-{3 + i:02d}T10:00:00Z', 'isFork': False,
              'primaryLanguage': {'name': 'HTML', 'color': '#e34c26'} if n == 'Portfolio' else {'name': 'Jupyter Notebook', 'color': '#DA5B0B'},
              'repositoryTopics': {'nodes': []}} for i, n in enumerate(names)]
    return {'contributionsCollection': {'contributionCalendar': {'totalContributions': 44, 'weeks': weeks}},
            'recent': {'commitContributionsByRepository': [
                {'repository': {'name': 'Portfolio', 'url': ''}, 'contributions': {'totalCount': 10}},
                {'repository': {'name': 'inesmastouri22', 'url': ''}, 'contributions': {'totalCount': 2}}]},
            'pinnedItems': {'nodes': []}, 'repositories': {'totalCount': 8, 'nodes': repos}}

# ------------------------------------------------------------------ activity card
def streaks(days):
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d['contributionCount'] else 0
        longest = max(longest, cur)
    cur = 0
    for i, d in enumerate(reversed(days)):
        if d['contributionCount']: cur += 1
        elif i == 0: continue          # today may still be empty
        else: break
    return cur, longest

def activity(u, mode):
    p = PAL[mode]
    cal = u['contributionsCollection']['contributionCalendar']
    weeks = cal['weeks']
    days = [d for w in weeks for d in w['contributionDays']]
    total = cal['totalContributions']
    cur, longest = streaks(days)
    active = sum(1 for d in days if d['contributionCount'])
    nrepo = u['repositories']['totalCount']
    counts = sorted(d['contributionCount'] for d in days if d['contributionCount'])
    q = lambda f: counts[min(len(counts) - 1, int(len(counts) * f))] if counts else 1
    cuts = [q(.25), q(.5), q(.75)]
    level = lambda c: 0 if c == 0 else 1 + sum(c > x for x in cuts)
    mx = max(counts) if counts else 1

    W = 1200
    recent = sorted(u['recent']['commitContributionsByRepository'], key=lambda r: -r['contributions']['totalCount'])
    H = 690 + max(1, len(recent)) * 44
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Activity: {total} contributions in the last year, current streak {cur} days, longest streak {longest} days.">',
         f'<style>{CSS}</style>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{p["raised"]}" stroke="{p["line"]}"/>',
         f'<g class="up" style="animation-delay:.05s"><text x="48" y="84" font-family="{SERIF}" font-size="52" font-weight="500" letter-spacing="-1" fill="{p["text"]}">Activity</text>',
         f'<text x="{W - 48}" y="84" text-anchor="end" font-family="{SANS}" font-size="15" fill="{p["muted"]}">Last 12 months · updated {dt.date.today().day} {dt.date.today().strftime("%b %Y")}</text></g>']
    # numbers, like the website
    nums = [(total, 'contributions in the last year'), (cur, 'day streak right now' if cur == 1 else 'days streak right now'),
            (longest, 'days longest streak' if longest != 1 else 'day longest streak'), (active, 'active days')]
    cw = (W - 96) / 4
    o.append(f'<line x1="48" x2="{W - 48}" y1="112" y2="112" stroke="{p["line"]}"/><line x1="48" x2="{W - 48}" y1="214" y2="214" stroke="{p["line"]}"/>')
    for i, (n, lab) in enumerate(nums):
        x = 48 + i * cw + (20 if i else 0)
        if i: o.append(f'<line x1="{48 + i * cw:.0f}" x2="{48 + i * cw:.0f}" y1="112" y2="214" stroke="{p["line"]}"/>')
        o.append(f'<g class="up" style="animation-delay:{.2 + i * .12:.2f}s"><text x="{x:.0f}" y="176" font-family="{SERIF}" font-size="64" fill="{p["text"]}">{n}</text>'
                 f'<text x="{x:.0f}" y="200" font-family="{SANS}" font-size="14" fill="{p["muted"]}">{lab}</text></g>')

    # 3D city of contributions: weeks run to the right, days go back into depth
    ox, oy = 150, 372
    wx, wy = 17.4, 1.5          # one week step
    dx, dy = -7.2, 12.2          # one day step (towards the viewer)
    ux, uy = wx / 2, wy / 2     # half a cell along a week
    vx, vy = dx / 2, dy / 2     # half a cell along a day
    cells = []
    for wi, w in enumerate(weeks):
        for d in w['contributionDays']:
            c = d['contributionCount']
            cells.append((wi, d['weekday'], c, level(c), d['date']))
    cells.sort(key=lambda t: (t[0] * wy + t[1] * dy, t[0]))
    shade = lambda hexc, k: '#%02x%02x%02x' % tuple(max(0, min(255, int(int(hexc[i:i + 2], 16) * k))) for i in (1, 3, 5))
    city = []
    for wi, di, c, lv, date in cells:
        cx, cy = ox + wi * wx + di * dx, oy + wi * wy + di * dy
        h = 2.5 if c == 0 else 10 + 104 * math.sqrt(c / mx)
        col = p['levels'][lv]
        A = (cx - ux - vx, cy - uy - vy); B = (cx + ux - vx, cy + uy - vy); C = (cx + ux + vx, cy + uy + vy); D = (cx - ux + vx, cy - uy + vy)
        up = lambda P: (P[0], P[1] - h)
        pts = lambda *ps: ' '.join(f'{x:.1f},{y:.1f}' for x, y in ps)
        top = f'<polygon points="{pts(up(A), up(B), up(C), up(D))}" fill="{shade(col, 1.12) if mode == "dark" or lv else col}"/>'
        right = f'<polygon points="{pts(up(B), up(C), C, B)}" fill="{shade(col, .72)}"/>'
        left = f'<polygon points="{pts(up(D), up(C), C, D)}" fill="{shade(col, .86)}"/>'
        if c:
            city.append(f'<g class="grow" style="animation-delay:{.4 + wi * .022:.2f}s">{left}{right}{top}</g>')
        else:
            city.append(left + right + top)
    o.append('<g>' + ''.join(city) + '</g>')
    # a pulse on today's tower
    last = [t for t in cells if t[4] == days[-1]['date']]
    if last:
        wi, di = last[0][0], last[0][1]
        c = last[0][2]
        tx, ty = ox + wi * wx + di * dx, oy + wi * wy + di * dy - (2.5 if c == 0 else 10 + 104 * math.sqrt(c / mx))
        o.append(f'<circle class="ping" cx="{tx:.1f}" cy="{ty:.1f}" r="4" fill="none" stroke="{p["alert"]}" stroke-width="1.5"/>'
                 f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3" fill="{p["alert"]}"/>')
    # river along the front edge, months and days
    fx0, fy0 = ox + 6 * dx - 20, oy + 6 * dy + 26
    fx1, fy1 = ox + (len(weeks) - 1) * wx + 6 * dx + 30, oy + (len(weeks) - 1) * wy + 6 * dy + 26
    rp = f'M{fx0:.0f},{fy0:.0f} C{fx0 + 260:.0f},{fy0 - 9:.0f} {fx1 - 460:.0f},{fy1 + 11:.0f} {fx1:.0f},{fy1:.0f}'
    o.append(f'<path d="{rp}" fill="none" stroke="{p["river"]}" stroke-width="9" stroke-linecap="round" opacity=".55"/>'
             f'<path class="flow" d="{rp}" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/>')
    seen = set()
    for wi, w in enumerate(weeks):
        d0 = dt.date.fromisoformat(w['contributionDays'][0]['date'])
        if d0.day <= 7 and d0.month not in seen and wi < len(weeks) - 1:
            seen.add(d0.month)
            x, y = ox + wi * wx + 6 * dx, oy + wi * wy + 6 * dy + 44
            o.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{SANS}" font-size="12" fill="{p["muted"]}">{d0.strftime("%b")}</text>')
    for di, lab in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
        x, y = ox + di * dx - 16, oy + di * dy + 4
        o.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{p["muted"]}">{lab}</text>')
    # legend
    lx, ly = 92, 240
    o.append(f'<text x="{lx - 10}" y="{ly + 4}" text-anchor="end" font-family="{SANS}" font-size="12" fill="{p["muted"]}">Less</text>')
    for i, col in enumerate(p['levels']):
        o.append(f'<rect x="{lx + i * 20}" y="{ly - 7}" width="13" height="13" rx="2" fill="{col}"/>')
    o.append(f'<text x="{lx + 104}" y="{ly + 4}" font-family="{SANS}" font-size="12" fill="{p["muted"]}">More</text>')

    # recent commits per repository, drawn as water pipes
    y0 = 652
    o.append(f'<line x1="48" x2="{W - 48}" y1="{y0 - 22}" y2="{y0 - 22}" stroke="{p["line"]}"/>'
             f'<text class="up" style="animation-delay:.6s" x="48" y="{y0 + 10}" font-family="{SERIF}" font-size="24" font-weight="600" fill="{p["text"]}">Last 30 days</text>')
    if not recent:
        o.append(f'<text x="250" y="{y0 + 10}" font-family="{SANS}" font-size="15" fill="{p["muted"]}">No public commits in the last 30 days.</text>')
    top = max([r['contributions']['totalCount'] for r in recent] or [1])
    for i, r in enumerate(recent):
        n = r['contributions']['totalCount']
        y = y0 + 10 + i * 44
        L = 40 + 400 * n / top
        x0 = 520
        path = f'M{x0},{y - 5} H{x0 + L:.0f}'
        o.append(f'<g class="up" style="animation-delay:{.7 + i * .12:.2f}s">'
                 f'<text x="250" y="{y}" font-family="{SANS}" font-size="16" font-weight="500" fill="{p["accent"]}">{esc(r["repository"]["name"])}</text>'
                 f'<path d="{path}" stroke="{p["pipeD"]}" stroke-width="10" stroke-linecap="round" fill="none"/>'
                 f'<path d="{path}" stroke="{p["pipe"]}" stroke-width="6" stroke-linecap="round" fill="none"/>'
                 f'<path class="pflow" style="animation-duration:{1.1 + i * .2:.1f}s" d="{path}" stroke="{p["accent"]}" stroke-width="3" stroke-linecap="round" fill="none"/>'
                 f'<text x="{x0 + L + 16:.0f}" y="{y}" font-family="{SANS}" font-size="14" fill="{p["muted"]}">{n} commit{"s" if n != 1 else ""}</text></g>')
    o.append('</svg>')
    return ''.join(o)

# ------------------------------------------------------------------ repository cards
def pick_repos(u):
    nodes = [r for r in u['repositories']['nodes'] if not r['isFork'] and r['name'].lower() != USER.lower()]
    pinned = [n['name'] for n in u['pinnedItems']['nodes'] if n]
    if pinned:
        byname = {r['name']: r for r in nodes}
        chosen = [byname[n] for n in pinned if n in byname]
        chosen += [r for r in nodes if r not in chosen]
    else:
        chosen = nodes
    return chosen[:MAX_REPOS]

def repo_card(r, i, mode):
    p, ill = PAL[mode], ILL[mode]
    W, H = 590, 190
    lang = r['primaryLanguage'] or {'name': 'Code', 'color': p['muted']}
    topics = [t['topic']['name'] for t in r['repositoryTopics']['nodes']]
    desc = r['description'] or ''
    v = VIG[VIG_ORDER[i % len(VIG_ORDER)]]
    v = re.sub(r'var\(--i-([a-zA-Z0-9]+)\)', lambda m: ill.get(m.group(1), ill.get(m.group(1).replace('land', 'hill'), '#888')), v)
    v = v.replace('var(--accent)', p['accent'])
    v = v.replace('id="vc"', '')
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Repository {esc(r["name"])}: {esc(desc or lang["name"])}">',
         f'<style>{CSS}</style><defs><linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{p["raised"]}"/><stop offset=".35" stop-color="{p["raised"]}" stop-opacity="0"/></linearGradient>'
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="10"/></clipPath></defs>',
         f'<g class="card" style="animation-delay:{.1 + i * .12:.2f}s"><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{p["raised"]}"/>',
         f'<svg x="{W - 230}" y="{H - 104}" width="230" height="104" viewBox="0 0 200 90" preserveAspectRatio="xMaxYMax meet" opacity="{.9 if mode == "light" else .8}">{v}</svg>',
         f'<rect x="{W - 240}" y="0" width="240" height="{H}" fill="url(#fadeL)"/>',
         f'<rect width="{W}" height="4" fill="{lang["color"] or p["accent"]}"/></g>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{p["line"]}"/>']
    name = r['name'].replace('-', ' ').replace('_', ' ')
    o.append(f'<text x="26" y="52" font-family="{SERIF}" font-size="27" font-weight="600" letter-spacing="-.3" fill="{p["text"]}">{esc(name)}</text>')
    o.append(f'<text x="{W - 26}" y="46" text-anchor="end" font-family="{SANS}" font-size="20" fill="{p["accent"]}">↗</text>')
    y = 82
    if desc:
        for line in wrap(desc, 15, W - 250):
            o.append(f'<text x="26" y="{y}" font-family="{SANS}" font-size="15" fill="{p["muted"]}">{esc(line)}</text>'); y += 21
    if topics:
        x = 26; y += 4
        for t in topics:
            w = tw(t, 12) + 18
            if x + w > W - 250: break
            o.append(f'<rect x="{x}" y="{y - 13}" width="{w:.0f}" height="20" rx="10" fill="none" stroke="{p["accent"]}" stroke-opacity=".45"/>'
                     f'<text x="{x + w / 2:.0f}" y="{y + 1}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{p["accent"]}">{esc(t)}</text>')
            x += w + 6
    by = H - 26
    meta = f'<circle cx="32" cy="{by - 5}" r="6" fill="{lang["color"] or p["accent"]}"/><text x="46" y="{by}" font-family="{SANS}" font-size="14" fill="{p["text"]}">{esc(lang["name"])}</text>'
    x = 46 + tw(lang['name'], 14) + 22
    if r['stargazerCount']:
        meta += f'<text x="{x:.0f}" y="{by}" font-family="{SANS}" font-size="14" fill="{p["muted"]}">★ {r["stargazerCount"]}</text>'; x += 52
    meta += f'<text x="{x:.0f}" y="{by}" font-family="{SANS}" font-size="14" fill="{p["muted"]}">Updated {fmt_date(r["pushedAt"])}</text>'
    o.append(meta + '</g></svg>')
    return ''.join(o)

def readme_block(repos):
    rows = []
    for k in range(0, len(repos), 2):
        cells = []
        for j, r in enumerate(repos[k:k + 2]):
            i = k + j
            cells.append(f'<a href="{r["url"]}"><picture><source media="(prefers-color-scheme: dark)" srcset="./profile/repo-{i + 1}-dark.svg" />'
                         f'<img src="./profile/repo-{i + 1}-light.svg" width="49%" alt="{esc(r["name"])}" /></picture></a>')
        rows.append('<p align="center">\n  ' + '\n  '.join(cells) + '\n</p>')
    return '\n'.join(rows)

def main():
    u = demo() if '--demo' in sys.argv else fetch()
    out = os.environ.get('OUT_DIR', 'profile')
    os.makedirs(out, exist_ok=True)
    repos = pick_repos(u)
    for f in os.listdir(out):
        if re.match(r'repo-\d+-(dark|light)\.svg$', f): os.remove(os.path.join(out, f))
    for mode in ('dark', 'light'):
        open(f'{out}/activity-{mode}.svg', 'w', encoding='utf-8').write(activity(u, mode))
        for i, r in enumerate(repos):
            open(f'{out}/repo-{i + 1}-{mode}.svg', 'w', encoding='utf-8').write(repo_card(r, i, mode))
    readme = os.environ.get('README', 'README.md')
    if os.path.exists(readme):
        s = open(readme, encoding='utf-8').read()
        s2 = re.sub(r'(<!-- REPOS:START -->).*?(<!-- REPOS:END -->)', lambda m: m.group(1) + '\n' + readme_block(repos) + '\n' + m.group(2), s, flags=re.S)
        if s2 != s: open(readme, 'w', encoding='utf-8').write(s2)
    print(f'{len(repos)} repository cards and the activity card written to {out}/')

if __name__ == '__main__':
    main()
