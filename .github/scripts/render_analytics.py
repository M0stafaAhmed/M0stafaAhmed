"""Render static profile cards from validated github-readme-stats SVG data."""
from decimal import Decimal
from html import escape
import re
import xml.etree.ElementTree as ET
from animated_cards import LANGUAGE_STYLE, language_motion

SVG = '{http://www.w3.org/2000/svg}'
BG, PANEL, BORDER = '#0C1322', '#142238', '#40526C'
INK, MUTED, CYAN, VIOLET = '#F1F5F9', '#C3D1E4', '#67E8F9', '#C4B5FD'
METRICS = (('stars', 'Stars earned'), ('commits', 'Commits · last year'),
           ('prs', 'Pull requests'), ('issues', 'Issues'),
           ('contribs', 'Repositories contributed to · last year'))
COLORS = ('#67E8F9', '#C4B5FD', '#86EFAC', '#FCD68D', '#FDA4AF', '#93C5FD')


ACTIVITY_MOTION = '<style>@media(prefers-reduced-motion:reduce){.activity-motion{display:none!important}}</style><g class="activity-motion" aria-hidden="true" pointer-events="none"><g transform="translate(291 76)" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.04;0.15;0.20;1" dur="12s" repeatCount="indefinite"/><path d="M0 -10 3 -3 10 -3 5 2 6 9 0 5 -6 9 -5 2 -10 -3 -3 -3Z" fill="none" stroke="#FCD68D" stroke-width="1.6" stroke-linejoin="round"><animateTransform attributeName="transform" type="rotate" values="-15;0;15;15" keyTimes="0;0.07;0.15;1" dur="12s" repeatCount="indefinite"/></path></g><g transform="translate(596 76)" opacity="0" stroke="#67E8F9" stroke-width="1.6" fill="none"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.20;0.24;0.35;0.40;1" dur="12s" repeatCount="indefinite"/><path d="M-13 0H13"/><circle cx="-10" r="3" fill="#142238"/><circle r="3" fill="#142238"/><circle cx="10" r="3" fill="#142238"/><circle cx="-10" r="2.3" fill="#67E8F9" stroke="none"><animate attributeName="cx" values="-10;-10;10;10" keyTimes="0;0.23;0.35;1" dur="12s" repeatCount="indefinite"/></circle></g><g transform="translate(291 167)" opacity="0" fill="none" stroke="#C4B5FD" stroke-width="1.6" stroke-linecap="round"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.40;0.44;0.55;0.60;1" dur="12s" repeatCount="indefinite"/><path d="M-6 -6V6M6 -6V-2Q6 3 -6 3" stroke-dasharray="32" stroke-dashoffset="32"><animate attributeName="stroke-dashoffset" values="32;32;0;0" keyTimes="0;0.42;0.53;1" dur="12s" repeatCount="indefinite"/></path><circle cx="-6" cy="-8" r="2.5"/><circle cx="-6" cy="8" r="2.5"/><circle cx="6" cy="-8" r="2.5"/></g><g transform="translate(596 167)" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.60;0.64;0.75;0.80;1" dur="12s" repeatCount="indefinite"/><circle r="8" fill="none" stroke="#FDA4AF" stroke-width="1.5"/><path d="M0 -4V1M0 4h.1" stroke="#FDA4AF" stroke-width="1.6" stroke-linecap="round"/><circle r="8" fill="none" stroke="#FDA4AF" opacity="0"><animate attributeName="r" values="8;8;12;12" keyTimes="0;0.64;0.74;1" dur="12s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;0;.65;0;0" keyTimes="0;0.63;0.65;0.75;1" dur="12s" repeatCount="indefinite"/></circle></g><rect x="21.5" y="238.5" width="597" height="61" rx="7" fill="none" stroke="#C4B5FD" stroke-width="2" opacity="0"><animate attributeName="opacity" values="0;0;.85;.85;0;0" keyTimes="0;0.80;0.84;0.92;0.97;1" dur="12s" repeatCount="indefinite"/></rect></g>'


def label(x, y, value, size=24, fill=INK, weight=500, anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'


def rect(x, y, w, h, fill=PANEL, stroke=BORDER, radius=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def card(title, description, height, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="640" '
            f'height="{height}" viewBox="0 0 640 {height}" role="img" aria-labelledby="title desc">\n'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>\n'
            + rect(1, 1, 638, height - 2, BG, BORDER, 16)
            + '<g font-family="Arial, Helvetica, sans-serif">' + body + '</g>\n</svg>\n').encode('utf-8')


def values(data, testid):
    root = ET.fromstring(data)
    return [' '.join(''.join(e.itertext()).split()) for e in root.iter(SVG + 'text')
            if e.get('data-testid') == testid]


def render_stats(data):
    metrics = []
    for key, name in METRICS:
        found = values(data, key)
        if len(found) != 1 or not re.fullmatch(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?[kKmMbBtT]?', found[0]) or len(found[0]) > 14:
            raise ValueError(f'Unexpected metric: {key}')
        metrics.append((name, found[0]))
    body = label(24, 38, 'Public GitHub activity', 29, CYAN, 700)
    for i, (name, value) in enumerate(metrics[:4]):
        x, y = 20 + i % 2 * 305, 55 + i // 2 * 91
        body += rect(x, y, 295, 81)
        body += label(x + 16, y + 27, name, 21, MUTED, 600)
        body += label(x + 16, y + 65, value, min(34, 420 // len(value)), INK, 700)
    body += rect(20, 237, 600, 64)
    body += label(36, 263, 'Repositories contributed to', 23, MUTED, 600)
    body += label(36, 287, 'Last year', 20, MUTED)
    body += label(602, 275, metrics[4][1], min(34, 280 // len(metrics[4][1])), VIOLET, 700, 'end')
    body += ACTIVITY_MOTION
    return card('Public GitHub activity', '; '.join(f'{name}: {value}' for name, value in metrics), 321, body)


def render_languages(data):
    entries = []
    for value in values(data, 'lang-name'):
        match = re.fullmatch(r'(.+?)\s+(\d{1,3}(?:\.\d{1,2})?)%', value)
        if not match or not 0 <= Decimal(match[2]) <= 100:
            raise ValueError('Unexpected language percentage')
        name, share = match[1], match[2]
        if len(name) > 100 or any(n == name for n, _ in entries):
            raise ValueError('Unexpected language name')
        entries.append((name, share))
    if not 1 <= len(entries) <= 6 or sum(Decimal(p) for _, p in entries) > Decimal('100.06'):
        raise ValueError('Unexpected language distribution')
    body = LANGUAGE_STYLE + label(24, 38, 'Repository languages', 29, VIOLET, 700)
    for i, (name, share) in enumerate(entries):
        y = 65 + i * 53
        short = name if len(name) <= 20 else name[:19] + '…'
        body += label(24, y + 17, short, 22, INK, 600)
        body += label(616, y + 17, share + '%', 22, MUTED, 600, 'end')
        body += rect(24, y + 25, 592, 10, PANEL, 'none', 5)
        width = Decimal(592) * Decimal(share) / 100
        if width:
            body += rect(24, y + 25, format(width, 'f'), 10, COLORS[i], 'none', min(5, width / 2))
        body += language_motion(i, y + 25, width, COLORS[i], len(entries))
    height = 65 + len(entries) * 53 + 42
    body += label(24, height - 20, 'Reported code distribution · not proficiency', 20, MUTED)
    return card('Repository languages', '; '.join(f'{name}: {share}%' for name, share in entries), height, body)


def render(cards):
    return {'stats.svg': render_stats(cards['stats.svg']),
            'languages.svg': render_languages(cards['languages.svg'])}
