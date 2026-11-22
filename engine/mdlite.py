"""Lightweight Markdown + inline [[id|label]] reference renderer to safe HTML."""
import html as H
import re

CODE_RE = re.compile(r'`([^`]+)`')
REF_RE = re.compile(r'\[\[([a-z0-9_-]+)(?:\|([^\]]+))?\]\]')
BOLD_RE = re.compile(r'\*\*(.+?)\*\*')
ITAL_RE = re.compile(r'(?<!\*)\*([^*\n]+?)\*(?!\*)')


def render_inline(text: str, titles: dict | None = None, roles: dict | None = None) -> str:
    """Render inline markdown and [[id|label]] synchronized ref buttons while protecting code spans."""
    titles = titles or {}
    roles = roles or {}
    slots = []

    def stash_code(m):
        slots.append(f'<code>{H.escape(m.group(1))}</code>')
        return f'\x00C{len(slots) - 1}\x00'

    s = CODE_RE.sub(stash_code, text)
    s = H.escape(s)

    def mk_ref(m):
        eid = m.group(1)
        label = m.group(2) or titles.get(eid) or eid
        role = roles.get(eid, '')
        cls = 'ref-chip' + (' is-anom' if role == 'anomaly' else (' is-rev' if role in ('revision', 'superseded') else ''))
        return f'<button type="button" class="{cls}" data-ref="{eid}">{label}</button>'

    s = REF_RE.sub(mk_ref, s)
    s = BOLD_RE.sub(r'<strong>\1</strong>', s)
    s = ITAL_RE.sub(r'<em>\1</em>', s)
    for idx, code_html in enumerate(slots):
        s = s.replace(f'\x00C{idx}\x00', code_html)
    return s


def render_markdown(md: str, titles: dict | None = None, roles: dict | None = None) -> str:
    """Render paragraphs and simple unordered lists into clean HTML."""
    out = []
    paras = re.split(r'\n\s*\n', md.strip())
    for block in paras:
        lines = [l.rstrip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        if all(l.lstrip().startswith(('- ', '* ')) for l in lines):
            items = ''.join(f'<li>{render_inline(l.lstrip()[2:], titles, roles)}</li>' for l in lines)
            out.append(f'<ul>{items}</ul>')
        else:
            joined = ' '.join(lines)
            out.append(f'<p>{render_inline(joined, titles, roles)}</p>')
    return ''.join(out)
