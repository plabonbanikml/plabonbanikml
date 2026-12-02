#!/usr/bin/env python3
"""Render an ASCII profile card; optionally fetch fresh public GitHub statistics."""
import argparse
import html
import io
import re
import json
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
USER = 'plabonbanikml'
STAT_FILE = ROOT / 'assets' / 'stats.json'
PALETTE = {' ': '#0a111c', '.': '#607388', ':': '#8195aa', '-': '#94a7b8', '=': '#a5b6c8', '+': '#b5c5d4', '*': '#c4d1dd', '#': '#d3dce7', '%': '#e1e8ef', '@': '#f0f5fa'}

def request(url, token, data=None):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-card', 'X-GitHub-Api-Version': '2022-11-28'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    if data is not None:
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, headers=headers, data=None if data is None else json.dumps(data).encode())
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

def fetch_stats(old):
    token = os.environ.get('GITHUB_TOKEN', '')
    base = 'https://api.github.com'
    user = request(f'{base}/users/{USER}', token)
    stars = 0
    page = 1
    while True:
        repos = request(f'{base}/users/{USER}/repos?type=owner&per_page=100&page={page}', token)
        stars += sum(repo['stargazers_count'] for repo in repos if not repo['fork'])
        if len(repos) < 100:
            break
        page += 1
    stats = {'repositories': user['public_repos'], 'stars': stars, 'followers': user['followers'], 'contributions': old.get('contributions')}
    if token:
        try:
            result = request(f'{base}/graphql', token, {'query': 'query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions}}}}', 'variables': {'login': USER}})
            stats['contributions'] = result['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']
        except (OSError, ValueError, KeyError, TypeError) as err:
            print('Contribution count unavailable; retaining previous value:', err)
    return stats

def esc(value):
    return html.escape(str(value), quote=True)

def render(stats):
    out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="620" viewBox="0 0 1080 620" role="img" aria-labelledby="title desc">
<title id="title">plabonbanikml — ASCII developer profile</title>
<desc id="desc">A terminal-inspired developer profile with a character-based portrait, AI and machine learning interests, education, projects and GitHub statistics.</desc>
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#111d2a"/><stop offset="1" stop-color="#0b111b"/></linearGradient>
  <linearGradient id="back" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#101923"/><stop offset="1" stop-color="#080d14"/></linearGradient>
  <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M 26 0 H 0 V 26" fill="none" stroke="#344355" stroke-width=".5" opacity=".16"/></pattern>
  <clipPath id="portraitClip"><rect x="34" y="107" width="448" height="439" rx="12"/></clipPath>
</defs>
<rect x="1" y="1" width="1078" height="618" rx="22" fill="url(#back)" stroke="#293746" stroke-width="2"/>
<path d="M 2 58 H 1078" stroke="#263544"/>
<circle cx="28" cy="29" r="5" fill="#f07879"/><circle cx="45" cy="29" r="5" fill="#e8b66f"/><circle cx="62" cy="29" r="5" fill="#79c99e"/>
<g font-family="'DejaVu Sans Mono', 'Courier New', monospace">
<text x="84" y="34" fill="#9aacbe" font-size="13">plabonbanikml / README.md</text>
<text x="1049" y="34" text-anchor="end" fill="#6b8198" font-size="11" letter-spacing="1.3">IDENTITY / 01</text>
<text x="34" y="88" fill="#72d8ca" font-size="11" letter-spacing="1.8">01 / ASCII PORTRAIT</text>
<text x="1045" y="88" text-anchor="end" fill="#72869b" font-size="11" letter-spacing="1.4">GITHUB PROFILE</text>
<rect x="34" y="107" width="448" height="439" rx="12" fill="#0a111b" stroke="#263544"/>
<rect x="34" y="107" width="448" height="439" rx="12" fill="url(#grid)"/>
<g clip-path="url(#portraitClip)">''']
    lines = (ROOT / 'assets' / 'portrait.txt').read_text().splitlines()
    # Position each character explicitly, keeping rendering deterministic across SVG viewers.
    out.append('<g font-family="monospace" font-size="9.25" font-weight="bold">')
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if ch != ' ':
                out.append(f'<text x="{46+c*5.57:.2f}" y="{123+r*8.56:.2f}" fill="{PALETTE[ch]}">{esc(ch)}</text>')
    out.append('''</g></g>
<path d="M 45 131 V 118 H 58 M 458 118 H 471 V 131 M 45 522 V 535 H 58 M 458 535 H 471 V 522" fill="none" stroke="#6cb6ac" stroke-width="1.2" opacity=".7"/>
<text x="34" y="568" font-size="10" fill="#73879b" letter-spacing="1.1">SOURCE: PHOTO / CHARACTER RENDER</text>
<path d="M 504 107 V 568" stroke="#273644"/>
<text x="528" y="123" font-size="12" fill="#72d8ca">plabonbanikml@github:~$</text>
<text x="716" y="123" font-size="12" fill="#c5d1dd">whoami</text>
<text x="528" y="162" font-size="25" font-weight="bold" fill="#edf3f9" letter-spacing="0.5">PLABON KRISHNA BANIK</text>
<text x="530" y="188" font-size="15" fill="#83cbd9">Computer Science &amp; Engineering Undergraduate</text>
<path d="M 528 205 H 1046" stroke="#2c3c4b"/>''')
    fields = [
        ('Status', 'Learning / Building / Experimenting'),
        ('University', 'United International University'),
        ('Location', 'Bangladesh'),
        ('Focus', 'Data Science / AI / Machine Learning'),
        ('Research', 'Reliable ML / Real-World Systems'),
        ('Languages', 'Python / Java / JavaScript / HTML / CSS'),
        ('ML Stack', 'PyTorch / TensorFlow / Scikit-learn'),
        ('Data', 'NumPy / Pandas / MySQL'),
        ('Tools', 'Git / GitHub / Docker / VS Code'),
    ]
    for i, (key, value) in enumerate(fields):
        y = 229 + i*22
        out.append(f'<text x="530" y="{y}" font-size="12.5" fill="#a8a0d8">{esc(key)}</text><path d="M 615 {y-4} H 643" stroke="#42556b" stroke-dasharray="2 4"/><text x="656" y="{y}" font-size="12.5" fill="#c8d5e1">{esc(value)}</text>')
    out.append('''<path d="M 528 421 H 1046" stroke="#2c3c4b"/>
<text x="530" y="443" font-size="11" fill="#72d8ca" letter-spacing="1.6">02 / SELECTED PROJECTS</text>
<text x="530" y="465" font-size="12" fill="#d0dbe6">FamilyTree</text><text x="680" y="465" font-size="12" fill="#8197aa">Full-stack family platform</text>
<text x="530" y="484" font-size="12" fill="#d0dbe6">AirSense</text><text x="680" y="484" font-size="12" fill="#8197aa">Air quality / machine learning</text>
<path d="M 528 501 H 1046" stroke="#2c3c4b"/>
<text x="530" y="521" font-size="10.5" fill="#72d8ca" letter-spacing="1.5">03 / GITHUB STATS</text>''')
    for x, label, key in [(530,'REPOS','repositories'),(662,'STARS','stars'),(790,'CONTRIB. / YR','contributions'),(928,'FOLLOWERS','followers')]:
        value = stats.get(key)
        value = f'{value:,}' if isinstance(value, int) else '—'
        out.append(f'<text x="{x}" y="543" font-size="9.5" fill="#8195a8" letter-spacing=".8">{label}</text><text x="{x}" y="568" font-size="20" font-weight="bold" fill="#edf3f9">{value}</text>')
    out.append('''<path d="M 34 583 H 1046" stroke="#283747"/>
<circle cx="39" cy="599" r="3" fill="#79c99e"/><text x="50" y="603" font-size="10" fill="#8da0b1">BUILD • LEARN • RESEARCH</text>
<text x="1046" y="603" text-anchor="end" font-size="10" fill="#768b9f">github.com/plabonbanikml</text>
</g></svg>''')
    return '\n'.join(out) + '\n'

def render_animation(svg):
    """Reveal only the ASCII portrait, one character row at a time."""
    import cairosvg
    from PIL import Image
    def raster(source):
        return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=source.encode('utf-8')))).convert('RGB')
    full = raster(svg)
    blank_svg, count = re.subn(r'(<g clip-path="url\(#portraitClip\)">).*?(</g></g>)', r'\1</g>', svg, count=1, flags=re.S)
    if count != 1:
        raise ValueError('Portrait group not found')
    blank = raster(blank_svg)
    palette = full.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    frames = [blank.quantize(palette=palette, dither=Image.Dither.NONE)]
    durations = [450]
    lines = (ROOT / 'assets' / 'portrait.txt').read_text().splitlines()
    for row in range(len(lines)):
        bottom = min(546, round(125 + row * 8.56))
        frame = blank.copy()
        box = (34, 107, 482, bottom)
        frame.paste(full.crop(box), box)
        frames.append(frame.quantize(palette=palette, dither=Image.Dither.NONE))
        durations.append(65)
    frames.append(full.quantize(palette=palette, dither=Image.Dither.NONE))
    durations.append(3500)
    frames[0].save(ROOT / 'assets' / 'profile.gif', save_all=True,
                   append_images=frames[1:], duration=durations, loop=0,
                   optimize=True, disposal=1)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fetch', action='store_true', help='Fetch public GitHub stats before rendering')
    args = parser.parse_args()
    stats = json.loads(STAT_FILE.read_text()) if STAT_FILE.exists() else {}
    if args.fetch:
        stats = fetch_stats(stats)
        STAT_FILE.write_text(json.dumps(stats, indent=2) + '\n')
    svg = render(stats)
    (ROOT / 'assets' / 'profile.svg').write_text(svg, encoding='utf-8')
    render_animation(svg)

if __name__ == '__main__':
    main()
