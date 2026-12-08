"""Decorative language motion and validated streak snapshot rendering."""
from datetime import date
from decimal import Decimal
from html import escape
import json

LANGUAGE_STYLE = '<style>@media(prefers-reduced-motion:reduce){.language-motion{display:none!important}}</style>'


def language_motion(i, y, width, color, count):
    if not 0 <= width <= 592 or not 0 <= i < count <= 6:
        raise ValueError('Unexpected language motion geometry')
    duration = 2 * count + 1
    start, end = i * 2, i * 2 + 1.8
    def timing(seconds):
        return ';'.join(f'{s / duration:.9f}' for s in seconds)
    # One row at a time; the border and fill pulse stay visible even on tiny bars.
    opacity = (f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
               f'keyTimes="{timing([0, start + .05, start + .25, start + 1.45, end, duration])}" '
               f'dur="{duration}s" repeatCount="indefinite"/>')
    row = (f'<g class="language-motion" aria-hidden="true" pointer-events="none" opacity="0">{opacity}'
           f'<rect x="13" y="{y - 34}" width="614" height="51" rx="9" fill="{color}" fill-opacity=".07" stroke="{color}" stroke-width="2"/>'
           f'<path d="M15 {y - 25}V{y + 7}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
    if width:
        w = format(width, 'f')
        radius = min(5, width / 2)
        head = min(Decimal(76), width)
        right = Decimal(24) + width
        row += (f'<defs><clipPath id="lang-clip-{i}"><rect x="24" y="{y}" width="{w}" height="10" rx="{radius}"/></clipPath></defs>'
                f'<g clip-path="url(#lang-clip-{i})">'
                f'<rect x="24" y="{y}" width="{w}" height="10" fill="#FFFFFF" opacity=".36"/>'
                f'<rect x="{24 - head}" y="{y}" width="{head}" height="10" fill="#FFFFFF" opacity=".92">'
                f'<animate attributeName="x" values="{24 - head};{24 - head};{right};{right}" '
                f'keyTimes="{timing([0, start + .25, start + 1.45, duration])}" dur="{duration}s" repeatCount="indefinite"/>'
                '</rect></g>')
    return row + '</g>'


def _number(value):
    if type(value) is not int or not 0 <= value <= 10**12:
        raise ValueError('Invalid streak count')
    return value


def _date(value):
    if not isinstance(value, str) or len(value) != 10:
        raise ValueError('Invalid streak date')
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError('Invalid streak date')
    return result


def _range(record):
    length = _number(record['length'])
    if not length:
        return length, None, None
    start, end = _date(record['start']), _date(record['end'])
    if (end - start).days + 1 != length:
        raise ValueError('Inconsistent daily streak range')
    return length, start, end


def render_streak(raw, snapshot_date, seed=False):
    if not 0 < len(raw) <= 65536:
        raise ValueError('Unexpected streak payload size')
    stats = json.loads(raw)
    if not isinstance(stats, dict) or stats.get('mode') != 'daily' or stats.get('excludedDays', []) != [] or 'error' in stats:
        raise ValueError('Unexpected streak payload')
    stamp = _date(snapshot_date)
    total = _number(stats['totalContributions'])
    current, cs, ce = _range(stats['currentStreak'])
    longest, ls, le = _range(stats['longestStreak'])
    first = _date(stats['firstContribution']) if total else None
    if current > longest or longest > total or any(d and (first is None or d < first or d > stamp) for d in (cs, ce, ls, le)) or (first and first > stamp):
        raise ValueError('Inconsistent streak data')
    def text(x, y, value, size=20, color='#C3D1E4', weight=500):
        return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>'
    def number(x, y, value, color='#F1F5F9'):
        value = f'{value:,}'
        return text(x, y, value, min(36, 235 // len(value)), color, 700)
    def dates(x, start, end):
        if start is None:
            return text(x, 213, 'No streak', 18)
        return text(x, 201, start.strftime('%d %b %Y'), 18) + text(x, 224, 'to ' + end.strftime('%d %b %Y'), 18)
    caption = ('Initial screenshot snapshot' if seed else 'Provider snapshot retrieved') + ' · ' + stamp.isoformat()
    desc = f'Total contributions: {total}; current streak: {current} days; longest streak: {longest} days. {caption}. Decorative motion is not live activity.'
    body = '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="270" viewBox="0 0 640 270" role="img" aria-labelledby="title desc">\n'
    body += '<title id="title">Contribution streaks</title><desc id="desc">' + escape(desc) + '</desc>\n'
    body += '<rect x="1" y="1" width="638" height="268" rx="16" fill="#0C1322" stroke="#40526C"/><g font-family="Arial, Helvetica, sans-serif">'
    body += text(320, 34, 'Contribution streaks', 27, '#C4B5FD', 700)
    body += '<path d="M213 54V229M427 54V229" stroke="#40526C" stroke-width="1.2"/>'
    body += number(106, 121, total) + number(320, 121, current) + number(534, 121, longest)
    body += text(106, 155, 'Total contributions', 19) + text(320, 181, 'Current streak', 21, '#67E8F9', 700) + text(534, 155, 'Longest streak', 19)
    body += text(106, 201, 'Since' if first else 'No contributions', 18)
    if first:
        body += text(106, 224, first.strftime('%d %b %Y'), 18)
    body += dates(320, cs, ce) + dates(534, ls, le)
    body += '<circle cx="320" cy="109" r="48" stroke="#C4B5FD" stroke-width="5" fill="none"/>'
    body += '<g transform="translate(320 59)"><circle r="13" fill="#0C1322"/><path d="M0 -15C11 -8 12 -1 7 7C3 14 -10 12 -10 3C-10 -3 -6 -5 -3 -10C-4 -3 3 -1 4 -7Z" fill="#67E8F9"/></g>'
    body += text(320, 253, caption, 16)
    body += '<style>@media(prefers-reduced-motion:reduce){.streak-motion{display:none!important}}</style>'
    body += '<g class="streak-motion" aria-hidden="true" pointer-events="none">'
    if current:
        body += '<circle cx="320" cy="109" r="48" fill="none" stroke="#67E8F9" stroke-width="5" stroke-linecap="round" stroke-dasharray="28 274" opacity=".9"><animateTransform attributeName="transform" type="rotate" from="-90 320 109" to="270 320 109" dur="5s" repeatCount="indefinite"/></circle>'
        body += '<g transform="translate(320 59)"><path d="M0 -10C6 -4 5 1 2 5C-2 8 -6 4 -5 0Z" fill="#FCD68D" opacity=".65"><animate attributeName="opacity" values=".25;.85;.25" dur="2.4s" repeatCount="indefinite"/></path></g>'
    body += '<path d="M42 169H170" stroke="#67E8F9" stroke-width="2" stroke-dasharray="18 110" opacity=".65"><animate attributeName="stroke-dashoffset" values="0;-128" dur="7s" repeatCount="indefinite"/></path>'
    if longest:
        body += '<path d="m525 170 5 5 11-12" fill="none" stroke="#FCD68D" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.48;.58;.84;1" dur="7s" repeatCount="indefinite"/></path>'
    return (body + '</g></g>\n</svg>\n').encode('utf-8')
