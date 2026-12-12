"""Lightweight Markdown + inline [[id|label]] reference renderer to safe HTML.

Supports headings (##–####), paragraphs, blockquotes (>), unordered (- / *) and
ordered (1.) lists, pipe tables, fenced code blocks, bold, italics, inline code,
safe Markdown links [label](https://...|#...), inline footnotes [^id] with
[^id]: definition blocks, and synchronized [[id|label]] ref chips.
"""
import html as H
import re

CODE_RE = re.compile(r'`([^`]+)`')
LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
FN_DEF_RE = re.compile(r'^\[\^([a-zA-Z0-9_-]+)\]:\s*(.+)$')
FN_REF_RE = re.compile(r'\[\^([a-zA-Z0-9_-]+)\]')
REF_RE = re.compile(r'\[\[([A-Za-z0-9._-]+)(?:\|([^\]]+))?\]\]')
BOLD_RE = re.compile(r'\*\*(.+?)\*\*')
ITAL_RE = re.compile(r'(?<!\*)\*([^*\n]+?)\*(?!\*)')
HDG_RE = re.compile(r'^(#{1,4})\s+(.+)$')
OL_RE = re.compile(r'^\d+\.\s+(.+)$')
TABLE_SEP_RE = re.compile(r'^\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?$')


def _safe_href(url: str) -> str | None:
    u = url.strip()
    if u.startswith(('https://', 'http://', '#')):
        return u
    return None


def render_inline(text: str, titles: dict | None = None, roles: dict | None = None, fn_nums: dict | None = None) -> str:
    """Render inline markdown, links, footnotes, and [[id|label]] ref buttons while protecting code spans."""
    titles = titles or {}
    roles = roles or {}
    fn_nums = fn_nums or {}
    slots: list[str] = []

    def stash(html_frag: str) -> str:
        slots.append(html_frag)
        return f'\x00S{len(slots) - 1}\x00'

    def stash_code(m):
        return stash(f'<code>{H.escape(m.group(1))}</code>')

    def stash_link(m):
        label, url = m.group(1), m.group(2)
        href = _safe_href(url)
        if not href:
            return stash(H.escape(label))
        ext = ' target="_blank" rel="noopener noreferrer"' if href.startswith(('http://', 'https://')) else ''
        return stash(f'<a href="{H.escape(href, quote=True)}"{ext}>{H.escape(label)}</a>')

    s = CODE_RE.sub(stash_code, text)
    s = LINK_RE.sub(stash_link, s)
    s = H.escape(s)

    def mk_ref(m):
        eid = m.group(1)
        # m.group(2) is already escaped; titles.get(eid) is raw and must be escaped!
        raw_lbl = m.group(2) if m.group(2) is not None else H.escape(str(titles.get(eid) or eid))
        role = roles.get(eid, '')
        cls = 'ref-chip' + (' is-anom' if role == 'anomaly' else (' is-rev' if role in ('revision', 'superseded') else ''))
        return stash(f'<button type="button" class="{cls}" data-ref="{H.escape(eid, quote=True)}">{raw_lbl}</button>')

    def mk_fn(m):
        fid = m.group(1)
        num = fn_nums.get(fid, fid)
        return stash(f'<sup class="fn-ref"><a href="#fn-{H.escape(fid, quote=True)}" data-fn="{H.escape(fid, quote=True)}">[{H.escape(str(num))}]</a></sup>')

    s = REF_RE.sub(mk_ref, s)
    s = FN_REF_RE.sub(mk_fn, s)
    s = BOLD_RE.sub(r'<strong>\1</strong>', s)
    s = ITAL_RE.sub(r'<em>\1</em>', s)
    for idx, frag in enumerate(slots):
        s = s.replace(f'\x00S{idx}\x00', frag)
    return s


def _split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [c.strip() for c in s.split('|')]


def render_markdown(md: str, titles: dict | None = None, roles: dict | None = None) -> str:
    """Render headings, paragraphs, blockquotes, lists, tables, code fences, and footnotes into safe HTML."""
    raw_lines = md.strip().splitlines()
    body_lines: list[str] = []
    footnotes: list[tuple[str, str]] = []
    fn_nums: dict[str, int] = {}
    in_fence = False
    for ln in raw_lines:
        if ln.strip().startswith('```'):
            in_fence = not in_fence
            body_lines.append(ln)
            continue
        if not in_fence:
            m = FN_DEF_RE.match(ln.strip())
            if m:
                fid, ftxt = m.group(1), m.group(2)
                if fid not in fn_nums:
                    fn_nums[fid] = len(footnotes) + 1
                    footnotes.append((fid, ftxt))
                continue
        body_lines.append(ln)

    out: list[str] = []
    i = 0
    n = len(body_lines)
    while i < n:
        ln = body_lines[i]
        st = ln.strip()
        if not st:
            i += 1
            continue
        if st.startswith('```'):
            code_buf = []
            i += 1
            while i < n and not body_lines[i].strip().startswith('```'):
                code_buf.append(body_lines[i])
                i += 1
            i += 1
            out.append(f'<pre class="dm"><code>{H.escape(chr(10).join(code_buf))}</code></pre>')
            continue
        mh = HDG_RE.match(st)
        if mh:
            lvl = min(4, max(3, len(mh.group(1)) + 1))
            out.append(f'<h{lvl}>{render_inline(mh.group(2), titles, roles, fn_nums)}</h{lvl}>')
            i += 1
            continue
        if '|' in st and i + 1 < n and TABLE_SEP_RE.match(body_lines[i + 1].strip()):
            hdr = _split_row(st)
            i += 2
            rows = []
            while i < n and '|' in body_lines[i] and body_lines[i].strip():
                rows.append(_split_row(body_lines[i]))
                i += 1
            thead = '<thead><tr>' + ''.join(f'<th>{render_inline(c, titles, roles, fn_nums)}</th>' for c in hdr) + '</tr></thead>'
            tbody = '<tbody>' + ''.join(
                '<tr>' + ''.join(f'<td>{render_inline(c, titles, roles, fn_nums)}</td>' for c in r) + '</tr>'
                for r in rows
            ) + '</tbody>'
            out.append(f'<div class="tw"><table>{thead}{tbody}</table></div>')
            continue
        if st.startswith('>'):
            qbuf = []
            while i < n and body_lines[i].lstrip().startswith('>'):
                qbuf.append(body_lines[i].lstrip()[1:].lstrip())
                i += 1
            out.append(f'<blockquote><p>{render_inline(" ".join(qbuf), titles, roles, fn_nums)}</p></blockquote>')
            continue
        if st.startswith(('- ', '* ')):
            items = []
            while i < n and body_lines[i].lstrip().startswith(('- ', '* ')):
                items.append(f'<li>{render_inline(body_lines[i].lstrip()[2:], titles, roles, fn_nums)}</li>')
                i += 1
            out.append('<ul>' + ''.join(items) + '</ul>')
            continue
        if OL_RE.match(st):
            items = []
            while i < n:
                mo = OL_RE.match(body_lines[i].strip())
                if not mo:
                    break
                items.append(f'<li>{render_inline(mo.group(1), titles, roles, fn_nums)}</li>')
                i += 1
            out.append('<ol>' + ''.join(items) + '</ol>')
            continue
        pbuf = []
        while i < n:
            cur = body_lines[i].strip()
            if not cur or cur.startswith(('```', '>', '- ', '* ')) or HDG_RE.match(cur) or OL_RE.match(cur):
                break
            if '|' in cur and i + 1 < n and TABLE_SEP_RE.match(body_lines[i + 1].strip()):
                break
            pbuf.append(body_lines[i].rstrip())
            i += 1
        out.append(f'<p>{render_inline(" ".join(pbuf), titles, roles, fn_nums)}</p>')

    if footnotes:
        items = ''.join(
            f'<li id="fn-{H.escape(fid, quote=True)}" data-fn-id="{H.escape(fid, quote=True)}">{render_inline(ftxt, titles, roles, fn_nums)}</li>'
            for fid, ftxt in footnotes
        )
        out.append(f'<ol class="r-footnotes">{items}</ol>')
    return ''.join(out)
