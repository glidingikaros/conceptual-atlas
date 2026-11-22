"""Lightweight Markdown + inline [[id|label]] reference renderer to safe HTML.

Supports paragraphs, blockquotes (>), unordered lists (- / *), bold, italics,
inline code, safe Markdown links [label](https://...|#...), inline footnotes
[^id] with [^id]: definition blocks, and synchronized [[id|label]] ref chips.
"""
import html as H
import re

CODE_RE = re.compile(r'`([^`]+)`')
LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
FN_DEF_RE = re.compile(r'^\[\^([a-zA-Z0-9_-]+)\]:\s*(.+)$')
FN_REF_RE = re.compile(r'\[\^([a-zA-Z0-9_-]+)\]')
REF_RE = re.compile(r'\[\[([a-z0-9_-]+)(?:\|([^\]]+))?\]\]')
BOLD_RE = re.compile(r'\*\*(.+?)\*\*')
ITAL_RE = re.compile(r'(?<!\*)\*([^*\n]+?)\*(?!\*)')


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
    slots = []

    def stash(html_frag: str) -> str:
        slots.append(html_frag)
        return f'\x00S{len(slots) - 1}\x00'

    def stash_code(m):
        return stash(f'<code>{H.escape(m.group(1))}</code>')

    def stash_link(m):
        label, url = m.group(1), m.group(2)
        href = _safe_href(url)
        if not href:
            return H.escape(label)
        ext = ' target="_blank" rel="noopener noreferrer"' if href.startswith(('http://', 'https://')) else ''
        return stash(f'<a href="{H.escape(href, quote=True)}"{ext}>{H.escape(label)}</a>')

    s = CODE_RE.sub(stash_code, text)
    s = LINK_RE.sub(stash_link, s)
    s = H.escape(s)

    def mk_ref(m):
        eid = m.group(1)
        label = m.group(2) or titles.get(eid) or eid
        role = roles.get(eid, '')
        cls = 'ref-chip' + (' is-anom' if role == 'anomaly' else (' is-rev' if role in ('revision', 'superseded') else ''))
        return f'<button type="button" class="{cls}" data-ref="{eid}">{label}</button>'

    def mk_fn(m):
        fid = m.group(1)
        num = fn_nums.get(fid, fid)
        return f'<sup class="fn-ref"><a href="#fn-{H.escape(fid, quote=True)}">[{H.escape(str(num))}]</a></sup>'

    s = REF_RE.sub(mk_ref, s)
    s = FN_REF_RE.sub(mk_fn, s)
    s = BOLD_RE.sub(r'<strong>\1</strong>', s)
    s = ITAL_RE.sub(r'<em>\1</em>', s)
    for idx, frag in enumerate(slots):
        s = s.replace(f'\x00S{idx}\x00', frag)
    return s


def render_markdown(md: str, titles: dict | None = None, roles: dict | None = None) -> str:
    """Render paragraphs, blockquotes, unordered lists, and footnotes into clean HTML."""
    raw_lines = md.strip().splitlines()
    body_lines = []
    footnotes = []
    fn_nums = {}
    for ln in raw_lines:
        m = FN_DEF_RE.match(ln.strip())
        if m:
            fid, ftxt = m.group(1), m.group(2)
            fn_nums[fid] = len(footnotes) + 1
            footnotes.append((fid, ftxt))
        else:
            body_lines.append(ln)

    out = []
    paras = re.split(r'\n\s*\n', '\n'.join(body_lines).strip())
    for block in paras:
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        if all(l.lstrip().startswith('>') for l in lines):
            qtext = ' '.join(l.lstrip()[1:].lstrip() for l in lines)
            out.append(f'<blockquote><p>{render_inline(qtext, titles, roles, fn_nums)}</p></blockquote>')
        elif all(l.lstrip().startswith(('- ', '* ')) for l in lines):
            items = ''.join(f'<li>{render_inline(l.lstrip()[2:], titles, roles, fn_nums)}</li>' for l in lines)
            out.append(f'<ul>{items}</ul>')
        else:
            joined = ' '.join(lines)
            out.append(f'<p>{render_inline(joined, titles, roles, fn_nums)}</p>')

    if footnotes:
        items = ''.join(
            f'<li id="fn-{H.escape(fid, quote=True)}">{render_inline(ftxt, titles, roles, fn_nums)}</li>'
            for fid, ftxt in footnotes
        )
        out.append(f'<ol class="r-footnotes">{items}</ol>')
    return ''.join(out)
