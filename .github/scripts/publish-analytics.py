from pathlib import Path
from datetime import datetime, timezone
from animated_cards import render_streak
import re
import sys
import xml.etree.ElementTree as ET
from render_analytics import render

SVG = '{http://www.w3.org/2000/svg}'
CARDS = {'stats.svg': '/api?', 'languages.svg': '/api/top-langs/?'}


def validate(path):
    data = path.read_bytes()
    if not 0 < len(data) <= 512_000:
        raise ValueError(f'{path}: invalid size')
    lower = data.lower()
    if any(x in lower for x in (b'<!doctype', b'<!entity', b'something went wrong', b'rate limit', b'could not fetch')):
        raise ValueError(f'{path}: error card or unsafe XML')
    root = ET.fromstring(data)
    if root.tag != SVG + 'svg' or not any(e.tag == SVG + 'text' and ''.join(e.itertext()).strip() for e in root.iter()):
        raise ValueError(f'{path}: not a populated SVG card')
    for e in root.iter():
        if e.tag in (SVG + 'script', SVG + 'foreignObject'):
            raise ValueError(f'{path}: active content')
        for k, v in e.attrib.items():
            local = k.rsplit('}', 1)[-1].lower()
            if local.startswith('on') or (local == 'href' and not v.startswith('#')):
                raise ValueError(f'{path}: external or active reference')
    return data


def publish(source, repo):
    cards = render({name: validate(source / name) for name in CARDS})
    readme = repo / 'README.md'
    original = readme.read_text(encoding='utf-8')
    updated = original
    for name, api in CARDS.items():
        target = f'./assets/analytics/{name}'
        pattern = r'(?<=src=")https://github-readme-stats\.vercel\.app' + re.escape(api) + r'[^"\n]+(?=")'
        updated, n = re.subn(pattern, target, updated)
        if n > 1 or (n == 0 and updated.count(f'src="{target}"') != 1) or updated.count(f'src="{target}"') != 1:
            raise ValueError(f'Unexpected README reference for {name}')
    out = repo / 'assets' / 'analytics'
    out.mkdir(parents=True, exist_ok=True)
    for name, data in cards.items():
        (out / name).write_bytes(data)
    if updated != original:
        readme.write_text(updated, encoding='utf-8')
    # Optional streak snapshot must never block the existing two cards.
    try:
        with (source / 'streak.json').open('rb') as handle:
            raw = handle.read(65537)
        streak = render_streak(raw, datetime.now(timezone.utc).date().isoformat())
        temp = out / 'streak.tmp'
        temp.write_bytes(streak)
        temp.replace(out / 'streak.svg')
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print(f'Streak snapshot retained ({type(exc).__name__})', file=sys.stderr)


if __name__ == '__main__':
    publish(Path(sys.argv[1]), Path(sys.argv[2]))
