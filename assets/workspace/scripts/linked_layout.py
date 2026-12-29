"""Plan several pages together. All coordinates here are estimates, never acceptance criteria."""

from __future__ import annotations

import itertools
import re
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Float:
    key: str
    unit: str
    position: int  # number of complete source blocks before it
    slots: tuple[int, ...]
    overhead: float  # top to following baseline, excluding scalable height
    scale: float  # image height per mm; fixed blocks have zero slope
    width: float
    source: float
    minimum: float
    maximum: float
    reference: int
    offset: int
    depth: float


@dataclass
class Model:
    body: list
    separators: list
    lines: list  # cumulative line counts by block
    headings: dict
    floats: list
    pitch: float
    height: float
    first: float
    seeds: dict
    pages: int
    cap: float


def paragraph_rows(start, end, tails, top, height, pitch):
    """Use actual bottom ink on every continuation page, not full text height."""
    first = top + 0.60 * pitch
    return sum(
        max(
            1,
            1
            + round(
                (
                    (end[1] if i == end[0] else top + height - tails[i + 1]['gap_bp'])
                    - (start[1] if i == start[0] else first)
                )
                / pitch
            ),
        )
        for i in range(start[0], end[0] + 1)
    )


def measure(text, objects, meta, cfg, report, ls):
    """Match PDF paragraph anchors and TeX units without guessing through missing marks."""
    if not meta or len(objects) < 2:
        return
    file = next(iter(objects.values())).get('file')
    tails = {t['page']: t for t in report['tails'] if t.get('file') == file}
    if not file or len(tails) < 2 or len({t['chapter'] for t in tails.values()}) != 1:
        return
    if any(t.get('gap_bp') is None for t in tails.values()):
        return
    first = min(tails)
    ps = [(a, b) for _, a, b in report['paragraphs'] if a[0] + 1 in tails]
    if any(b[0] + 1 not in tails or b[0] < a[0] for a, b in ps):
        return
    pitch, top, height = report['flow_line_bp'], report['top'], report['height']
    if not ps or any(i not in tails for i in range(first, max(tails) + 1)):
        return
    blocks = ls.pieces(text)
    # Keep trailing whitespace even when the last source block is a float.
    if len(blocks) > 1 and not blocks[-1].strip():
        blocks[-3:] = [''.join(blocks[-3:])]
    body, heads, bounds, refs, fixed, marks = [], {}, [], {}, set(), []
    at = 0
    locked = set()
    for i, u in enumerate(blocks[::2]):
        raw = u.strip()
        key = meta[i][0] if i in meta else None
        # A hand-fixed or locked simple block may occupy space, but is
        # never itself resized, moved or crossed by another float.
        if not key and raw.startswith((r'\begin{figure}[H]', r'\begin{cqutable}[H]')):
            label = re.search(r'\\label\{([^}]+)\}', raw)
            if (
                label
                and label[1] in objects
                and raw.count(r'\begin{figure}') + raw.count(r'\begin{cqutable}') == 1
                and raw.endswith((r'\end{figure}', r'\end{cqutable}'))
            ):
                key = label[1]
                locked.add(key)
        if key:
            o = objects[key]
            if not all(k in o for k in ('page', 'y', 'ref_page', 'ref_y')) or o['ref_page'] not in tails:
                return
            if not o.get('rows') or {x['page'] for x in o['rows']} != {o['page']}:
                return
            bounds.append((key, u, len(body)))
            continue
        head = ls.SOURCE_HEAD.match(raw)
        count = 1
        if head:
            heads[len(body) + 1] = ('chapter', 'section', 'subsection', 'subsubsection').index(head[1])
        elif raw.startswith(r'\begin{cquenum}') and raw.endswith(r'\end{cquenum}'):
            count = len(re.findall(r'\\item\b', raw))
        elif not ls.plain(u):
            # A lead-in and the following list form a protected boundary.
            if not raw.endswith(('：', ':')) or r'\begin' in raw or r'\[' in raw:
                return
            fixed.add(len(body) + 1)
        if count < 1 or at + count > len(ps):
            return
        body.append(u)
        marks.append(ps[at : at + count])
        at += count
        for x in ls.REF.finditer(re.sub(r'(?<!\\)%[^\n]*', '', raw)):
            refs.setdefault(x[1], len(body))
    if (
        at != len(ps)
        or not body
        or len(bounds) != len(objects)
        or [b[0] for b in bounds] != list(objects)
    ):
        return
    lines = [0]
    for group in marks:
        lines.append(lines[-1] + sum(paragraph_rows(a, b, tails, top, height, pitch) for a, b in group))
    floats = []
    level = cfg.get('_flex', 0)
    for j, (key, u, position) in enumerate(bounds):
        o = objects[key]
        ref = refs.get(key)
        if not ref or not position or ref > position or not o.get('ref_page'):
            return
        # Include titles, table bodies and the template's shared outer skip.
        page, y = o['page'], o['y']
        if page not in tails:
            return
        following = bounds[j + 1] if j + 1 < len(bounds) else None
        if following and following[2] == position:
            nxt = objects[following[0]]
            nextpage, after = nxt['page'], nxt['y'] + pitch
        elif position < len(marks):
            number, after = marks[position][0][0]
            nextpage = number + 1
        else:
            nextpage = -1
        if nextpage != page:
            after = top + height - tails[page]['gap_bp'] + 2.2 * pitch
        total = after - y
        if total < pitch:
            return
        width = slope = source = low = high = 0.0
        col = o.get('columns', [])
        if (
            key not in locked
            and cfg.get('allow_resize')
            and len(col) == 1
            and col[0].get('source_mm')
            and o.get('width_mm', 0) > 0
            and o.get('image_bp', 0) > 0
            and ls.SINGLE.search(u)
        ):
            width, source = o['width_mm'], col[0]['source_mm']
            if source <= 0:
                return
            slope = o['image_bp'] / width
            total = round((total - o['image_bp']) / pitch) * pitch
            if total <= 0:
                return
            floor = max(120.0, cfg.get('min_width_mm', 120))
            low = min(source, floor * (100 - level) / 100)
            high = min(150.0, source * (100 + level) / 100)
        # No intervening headings outside the owner's subtree. A table may
        # cross headings only as allowed by the existing chapter policy.
        depth = max((i for i in heads if i <= ref), default=0)
        limit = (
            heads.get(depth, 0)
            if o['type'] == 'figure'
            else int(not cfg.get('allow_cross_section', True))
        )
        end = next((i - 1 for i, d in heads.items() if i > ref and d <= limit), len(body))
        slots = tuple(i for i in range(ref, end + 1) if i not in heads and i not in fixed)
        if key in locked:
            slots = (position,) if position in slots else ()
        if not slots:
            return
        a = marks[ref - 1][0][0]
        ry = o['ref_y']
        if not a[0] <= o['ref_page'] - 1 <= marks[ref - 1][-1][1][0]:
            return
        offset = paragraph_rows(a, [o['ref_page'] - 1, ry], tails, top, height, pitch) - 1
        prevpage, prevy = marks[position - 1][-1][1]
        delta = y - prevy - pitch if prevpage + 1 == page else 0
        floats.append(
            Float(
                key,
                u,
                position,
                slots,
                total,
                slope,
                width,
                source,
                low,
                high,
                ref,
                min(offset, lines[ref] - lines[ref - 1] - 1),
                delta if 0 < delta < pitch * 0.35 else 0.11 * pitch,
            )
        )
    # A verified clean prefix can remain byte-for-byte unchanged. Restart at
    # a whole paragraph or a natural continuation, never insert at that split.
    seeds = {0: (0, 0)}
    for page in range(first + 1, max(tails) + 1):
        if tails[page - 1]['over']:
            break
        cursor = 0
        for a, b in ps:
            if a[0] + 1 >= page:
                break
            e = b if b[0] + 1 < page else [page - 2, top + height - tails[page - 1]['gap_bp']]
            cursor += paragraph_rows(a, e, tails, top, height, pitch)
        seeds[page - first] = (cursor, sum(o['page'] < page for o in objects.values()))
    return Model(
        body,
        blocks[1::2],
        lines,
        heads,
        floats,
        pitch,
        height,
        ps[0][0][1] - top - pitch,
        seeds,
        len(tails),
        min(1.5, cfg.get('max_pages', 1.5)),
    )


def choices(f, cfg):
    """Legal (level, actual minimum, actual maximum) intervals, including source-capped points."""
    if not f.scale:
        return [(0, 0.0, 0.0)]
    floor = max(120.0, cfg.get('min_width_mm', 120))
    levels = []
    for z in (0, 5, 10):
        if z > cfg.get('_flex', 0):
            break
        high = min(150.0, f.source * (100 + z) / 100)
        low = min(high, floor * (100 - z) / 100)
        levels.append((z, low, high))
    return levels


def fit(items, start, floor, ceiling, target, cfg):
    """Try the original band first. The search is local to one physical page."""
    best = None
    for intervals in itertools.product(*(choices(f, cfg) for f in items)):
        widths = [min(hi, max(lo, f.width)) for f, (_, lo, hi) in zip(items, intervals)]
        bottom = start + sum(f.scale * w for f, w in zip(items, widths))
        # Preserve the current layout when it already fits this page.
        if not floor + 1 <= bottom <= ceiling - 1:
            for i, (f, (_, lo, hi)) in enumerate(zip(items, intervals)):
                if f.scale:
                    new = max(lo, min(hi, widths[i] + (target - bottom) / f.scale))
                    bottom += (new - widths[i]) * f.scale
                    widths[i] = new
        if not floor - 0.001 <= bottom <= ceiling + 0.001:
            continue
        penalty = sum(
            (z / 5) ** 2 + abs(w - f.width) / max(1, f.width)
            for f, w, (z, _, _) in zip(items, widths, intervals)
        )
        penalty += max(0, 2 - min(ceiling - bottom, bottom - floor)) * 0.25
        if best is None or penalty < best[0]:
            best = (penalty, widths, [v[0] for v in intervals])
    return best


def resize(f, w, level, cfg, ls):
    if not f.scale:
        return f.unit
    old = ls.FLEX.search(f.unit)
    if abs(f.width - w) < 0.0001 and int(old[1] if old else 0) == level:
        return f.unit
    # Below the smallest column the image is centered at its registered cap.
    column = max(w, max(120.0, cfg.get('min_width_mm', 120)) * (100 - level) / 100)
    tier = 'medium' if column < 140 else 'full'
    mark = r'\cquFigureFlex{' + str(level) + '}\n' if level else ''
    return ls.SINGLE.sub(
        lambda m: mark + r'\cqufigureimage{' + tier + '}{' + f'{column:.5f}mm' + '}{' + m[3] + '}',
        ls.FLEX.sub('', f.unit),
        count=1,
    )


def transitions(m, start, page, cfg, ls):
    """Enumerate reachable page ends. Within a paragraph only text may flow."""
    unit, h = m.pitch, m.height
    boundary = {line: i for i, line in enumerate(m.lines)}
    extra = {m.lines[i - 1] for i, d in m.headings.items() if d == 1}
    if m.headings.get(1) == 0:
        extra.add(m.lines[1])
    protected = {m.lines[i] + n for i in m.headings for n in (0, 1)}
    end = (m.lines[-1], len(m.floats))
    y = m.first if page == 0 else -0.40 * unit
    # Each edge contains all operations for one page. The search never
    # materializes the Cartesian product of choices across the whole chapter.
    stack = [(*start, y, y, (), '', ())]
    while stack:
        k, j, a, b, placed, prev, steps = stack.pop()
        final = (k, j) == end
        # Work in baseline coordinates. The last caption is about 2.3
        # pitches above the next body baseline. These approximate offsets
        # only prune proposals; the acceptance threshold is unrounded PDF ink.
        shift = 2.30 * unit if prev == 'f' else 0
        ceiling = h - (0.40 if prev == 'f' else 0.075) * unit
        floor = h - 1.01 * unit if prev == 'f' else h - 0.99 * unit
        if a - shift > ceiling:
            continue
        if prev and (final or b - shift >= floor and k not in protected):
            items = [m.floats[i] for i, _, _ in placed]
            low = sum(f.minimum * f.scale for f in items)
            result = fit(
                items, a - shift - low, 0 if final else floor, ceiling, ceiling - unit * 0.45, cfg
            )
            if result:
                penalty, widths, levels = result
                delta, edits = 0.0, []
                for (idx, slot, base), f, w, level in zip(placed, items, widths, levels):
                    raw = resize(f, w, level, cfg, ls)
                    penalty += 0.3 * abs(slot - f.position)
                    edits.append((idx, slot, w, level, base + delta, raw))
                    delta += f.scale * (w - f.minimum)
                yield (k, j), edits, steps, penalty
        if j < len(m.floats):
            f = m.floats[j]
            slot = boundary.get(k)
            # Only the per-page estimate is bounded. Local search still
            # handles many tiny blocks, continuation rows and complex TeX.
            if slot in f.slots and len(placed) < 5:
                gap = -unit if prev == 'f' else 0.4 * unit if not prev else unit + f.depth
                size = gap + f.overhead
                stack.append(
                    (
                        k,
                        j + 1,
                        a + size + f.scale * f.minimum,
                        b + size + f.scale * f.maximum,
                        placed + ((j, slot, a + gap),),
                        'f',
                        steps,
                    )
                )
            if k >= m.lines[f.slots[-1]]:
                continue
        if k < end[0]:
            step = (0 if prev == 'f' else unit) + (unit if k in extra and prev == 't' else 0)
            stack.append(
                (k + 1, j, a + step, b + step, placed, 't', steps + ((k, a + step, len(placed)),))
            )


def render(m, ops):
    insertions = defaultdict(list)
    for i, f in enumerate(m.floats):
        if i in ops:
            pos, _, _, raw = ops[i]
        else:
            pos, raw = f.position, f.unit
        insertions[pos].append(raw)
    out = []
    for i, raw in enumerate(m.body, 1):
        out.append(raw)
        out.extend(insertions[i])
    return ''.join(x + y for x, y in itertools.zip_longest(out, m.separators, fillvalue=''))


def plan(m, cfg, ls, trace=None):
    """Keep competing paths per (next text line, next float). Recheck whole plans in TeX."""
    beam = cfg.get('linked_beam', 6)
    paths, winners = {}, []
    end = m.lines[-1], len(m.floats)
    references = {i: m.lines[f.reference - 1] + f.offset for i, f in enumerate(m.floats)}
    tested = 0
    active_refs = set(references.values())
    for page in range(m.pages + 1):
        if page in m.seeds:
            paths[m.seeds[page]] = [(0.0, {}, {})]
        new = defaultdict(list)
        for state, options in paths.items():
            for dest, edits, steps, cost in transitions(m, state, page, cfg, ls):
                tested += 1
                delta = [0.0]
                for i, _, w, _, _, _ in edits:
                    f = m.floats[i]
                    delta.append(delta[-1] + (w - f.minimum) * f.scale)
                hits = {k: page + (y + delta[j]) / m.height for k, y, j in steps if k in active_refs}
                for score, ops, seen in options:
                    if (
                        not ops
                        and page + 1 in m.seeds
                        and all(
                            m.floats[i].position == slot and m.floats[i].unit == raw
                            for i, slot, _, _, _, raw in edits
                        )
                    ):
                        continue  # The measured, unchanged prefix is already a seed.
                    refs = seen | hits
                    total = score + cost
                    updated = ops.copy()
                    for idx, slot, w, level, y, raw in edits:
                        distance = page + y / m.height - refs.get(references[idx], page + y / m.height)
                        if distance > m.cap + 0.015:
                            break
                        updated[idx] = (slot, w, level, raw)
                    else:
                        if dest == end:
                            winners.append((page, total, updated))
                        else:
                            new[dest].append((total, updated, refs))
        paths = {key: sorted(group, key=lambda x: x[0])[:beam] for key, group in new.items()}
        if winners or (not paths and page + 1 not in m.seeds):
            break
    out = []
    seen = set()
    for page, cost, ops in sorted(winners, key=lambda w: w[:2]):
        source = render(m, ops)
        if source in seen:
            continue
        seen.add(source)
        changes = [
            f'{m.floats[i].key}→段{slot}' + (f' {w:.2f}mm({level}%)' if w else '')
            for i, (slot, w, level, raw) in ops.items()
            if slot != m.floats[i].position or raw != m.floats[i].unit
        ]
        if len(changes) < 2:
            continue
        out.append(('跨页联动 ' + ' / '.join(changes), source))
        if len(out) >= beam:
            break
    if trace is not None:
        trace.append(
            {
                'method': 'linked',
                'flex': cfg.get('_flex', 0),
                'objects': len(m.floats),
                'page_transitions': tested,
                'beam': beam,
                'candidates': len(out),
                'estimated_pages': winners[0][0] + 1 if winners else None,
            }
        )
    return out
