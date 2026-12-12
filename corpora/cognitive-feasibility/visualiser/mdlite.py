"""Small Markdown + LaTeX renderer for the taxonomy files.

Only the constructs these files use: headings, paragraphs, nested lists, pipe tables,
blockquotes, fenced code, display and inline math ($…$), **bold**, *italic*, `code`, links.
LaTeX is turned into Unicode text with <sub>/<sup>; no external math library.
"""

import html
import re

# ---------------------------------------------------------------- LaTeX → HTML

SYM = {
    'theta': 'θ', 'tau': 'τ', 'sigma': 'σ', 'Delta': 'Δ', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ',
    'delta': 'δ', 'kappa': 'κ', 'mu': 'μ', 'nu': 'ν', 'rho': 'ρ', 'Pi': 'Π', 'Sigma': 'Σ', 'Theta': 'Θ',
    'le': '≤', 'ge': '≥', 'ne': '≠', 'approx': '≈', 'sim': '∼', 'll': '≪', 'gg': '≫', 'pm': '±',
    'mid': ' ∣ ', 'in': ' ∈ ', 'prec': ' ≺ ', 'parallel': ' ∥ ', 'circ': ' ∘ ', 'times': '×', 'cdot': '·',
    'to': ' → ', 'rightarrow': ' → ', 'leftarrow': ' ← ', 'leftrightarrow': ' ↔ ', 'implies': ' ⟹ ',
    'exists': '∃', 'forall': '∀', 'partial': '∂', 'infty': '∞', 'prod': '∏', 'int': '∫', 'dots': '…',
    'max': 'max', 'min': 'min', 'log': 'log',
    'quad': ' ', ';': ' ', ',': ' ', '!': '', ' ': ' ', ':': ' ',
    'big': '', 'Big': '', 'bigg': '', 'left': '', 'right': '',
    '{': '{', '}': '}', '%': '%', '$': '$', '|': '‖', '#': '#', '&': '&amp;', '_': '_',
}
CAL = {'A': '𝒜', 'T': '𝒯', 'E': 'ℰ', 'S': '𝒮', 'N': '𝒩'}
BB = {'I': '𝕀', 'R': 'ℝ', 'E': '𝔼'}
TEXTY = {'text', 'mathrm', 'operatorname', 'textbf', 'mathit'}


class _Tex:
    def __init__(self, s):
        self.s, self.i = s, 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ''

    def group_raw(self):
        """Return raw text of a {...} group (for \\text)."""
        if self.peek() != '{':
            return ''
        depth, start = 0, self.i
        while self.i < len(self.s):
            c = self.s[self.i]
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    self.i += 1
                    return self.s[start + 1:self.i - 1]
            self.i += 1
        return self.s[start + 1:]

    def atom(self):
        """One argument: a {group}, a \\command, or a single character."""
        while self.peek() == ' ':
            self.i += 1
        c = self.peek()
        if c == '{':
            self.i += 1
            out = self.seq('}')
            self.i += 1
            return out
        if c == '\\':
            return self.command()
        self.i += 1
        return html.escape(c)

    def command(self):
        self.i += 1  # backslash
        m = re.match(r'[A-Za-z]+', self.s[self.i:])
        if not m:
            c = self.peek()
            self.i += 1
            if c == '\\':
                return '<br>'
            return SYM.get(c, html.escape(c))
        name = m.group(0)
        self.i += len(name)
        if name in TEXTY:
            return html.escape(self.group_raw())
        if name == 'mathbf':
            return '<b>' + self.atom() + '</b>'
        if name == 'mathcal':
            raw = self.group_raw()
            return ''.join(CAL.get(ch, ch) for ch in raw)
        if name == 'mathbb':
            raw = self.group_raw()
            return ''.join(BB.get(ch, ch) for ch in raw)
        if name in ('frac', 'tfrac'):
            a, b = self.atom(), self.atom()
            if name == 'tfrac' and a == '1' and b == '2':
                return '½'
            wrap = lambda x: x if re.fullmatch(r'[\w∂θσΔ ]+', re.sub('<[^>]+>', '', x)) else '(' + x + ')'
            return wrap(a) + '⁄' + wrap(b)
        if name == 'sqrt':
            return '√(' + self.atom() + ')'
        if name == 'bar':
            return self.atom() + '̄'
        if name == 'dot':
            return self.atom() + '̇'
        if name == 'hat':
            return self.atom() + '̂'
        if name == 'begin':
            self.group_raw()
            body = self.seq(None, stop_cmd='end')
            self.group_raw()
            rows = [r.strip() for r in body.split('<br>') if r.strip()]
            return '<span class="cases">' + ''.join(f'<span>{r}</span>' for r in rows) + '</span>'
        if name in SYM:
            return SYM[name]
        return html.escape('\\' + name)

    def seq(self, stop, stop_cmd=None):
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            if stop and c == stop:
                break
            if stop_cmd and self.s.startswith('\\' + stop_cmd, self.i):
                self.i += 1 + len(stop_cmd)
                break
            if c in '_^':
                self.i += 1
                arg = self.atom()
                tag = 'sub' if c == '_' else 'sup'
                out.append(f'<{tag}>{arg}</{tag}>')
            elif c == '\\':
                out.append(self.command())
            elif c == '{':
                self.i += 1
                out.append(self.seq('}'))
                self.i += 1
            elif c == '&':
                self.i += 1
                out.append(' ')
            elif c == '}':
                self.i += 1
            else:
                self.i += 1
                out.append('\u2212' if c == '-' else html.escape(c))
        return ''.join(out)


def tex(s):
    out = _Tex(s).seq(None)
    out = re.sub(r' {2,}', ' ', out)
    return out.strip()


def tex_plain(s):
    return html.unescape(re.sub(r'<[^>]+>', '', tex(s)))


# ---------------------------------------------------------------- inline Markdown

def _safe_href(href):
    h = (href or '').strip()
    lo = h.lower()
    if lo.startswith(('http://', 'https://', 'mailto:', '#', '/', './', '../')):
        return h
    return None


def inline(s):
    keep = []

    def stash(fragment):
        keep.append(fragment)
        return f'\x00{len(keep) - 1}\x00'

    def _mk_link(m):
        safe = _safe_href(m[2])
        lbl = inline(m[1])
        if not safe:
            return stash(lbl)
        return stash(f'<a href="{html.escape(safe, quote=True)}">{lbl}</a>')

    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', _mk_link, s)
    s = re.sub(r'\$\$(.+?)\$\$', lambda m: stash(f'<span class="dm">{tex(m[1])}</span>'), s)
    s = re.sub(r'(?<!\\)\$(.+?)(?<!\\)\$', lambda m: stash(f'<span class="m">{tex(m[1])}</span>'), s)
    s = re.sub(r'`([^`]+)`', lambda m: stash(f'<code>{html.escape(m[1])}</code>'), s)
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', s)
    s = s.replace('\\*', '*')
    while '\x00' in s:
        s = re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m[1])], s)
    return s


def plain(s):
    """Inline Markdown to plain text (for labels and search)."""
    return html.unescape(re.sub(r'<[^>]+>', '', inline(s))).strip()


# ---------------------------------------------------------------- blocks

def split_row(line):
    cells, cur, in_math = [], '', False
    body = line.strip()
    if body.startswith('|'):
        body = body[1:]
    if body.endswith('|'):
        body = body[:-1]
    for ch in body:
        if ch == '$':
            in_math = not in_math
        if ch == '|' and not in_math:
            cells.append(cur.strip())
            cur = ''
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


LIST_RE = re.compile(r'^(\s*)([-*]|\d+\.)\s+(.*)$')


def blocks(lines):
    """Split numbered lines [(lineno, text)] into blocks with their line numbers.

    Block kinds: para, list, table, quote, code, math, hr, heading.
    """
    out, i = [], 0
    n = len(lines)
    while i < n:
        no, text = lines[i]
        st = text.strip()
        if not st:
            i += 1
            continue
        if re.fullmatch(r'-{3,}|\*{3,}', st):
            out.append({'kind': 'hr', 'lines': [no]})
            i += 1
            continue
        if st.startswith('```'):
            j, body = i + 1, []
            while j < n and not lines[j][1].strip().startswith('```'):
                body.append(lines[j][1])
                j += 1
            out.append({'kind': 'code', 'lang': st[3:].strip(), 'text': '\n'.join(body),
                        'lines': [l for l, _ in lines[i:j + 1]]})
            i = j + 1
            continue
        if st.startswith('#'):
            m = re.match(r'(#+)\s+(.*)', st)
            out.append({'kind': 'heading', 'level': len(m[1]), 'text': m[2], 'lines': [no]})
            i += 1
            continue
        if st.startswith('$$'):
            out.append({'kind': 'math', 'text': st.strip('$').strip(), 'lines': [no]})
            i += 1
            continue
        if st.startswith('|'):
            j = i
            while j < n and lines[j][1].strip().startswith('|'):
                j += 1
            rows = [(l, split_row(t)) for l, t in lines[i:j]]
            header = rows[0][1]
            body = [r for r in rows[2:]]
            out.append({'kind': 'table', 'header': header, 'rows': body,
                        'lines': [l for l, _ in lines[i:j]], 'head_lines': [rows[0][0], rows[1][0]]})
            i = j
            continue
        if st.startswith('>'):
            j, inner = i, []
            while j < n and lines[j][1].strip().startswith('>'):
                inner.append((lines[j][0], re.sub(r'^\s*>\s?', '', lines[j][1])))
                j += 1
            out.append({'kind': 'quote', 'inner': inner, 'lines': [l for l, _ in lines[i:j]]})
            i = j
            continue
        if LIST_RE.match(text):
            j, items = i, []
            while j < n:
                t = lines[j][1]
                if not t.strip():
                    # a blank line ends the list unless the next line continues it
                    k = j + 1
                    if k < n and (LIST_RE.match(lines[k][1]) or lines[k][1].startswith('   ')):
                        j = k
                        continue
                    break
                m = LIST_RE.match(t)
                if m:
                    items.append({'indent': len(m[1].replace('\t', '    ')), 'ordered': m[2][0].isdigit(),
                                  'num': m[2], 'text': [m[3]], 'lines': [lines[j][0]]})
                elif t.startswith((' ', '\t')) and items:
                    items[-1]['text'].append(t.strip())
                    items[-1]['lines'].append(lines[j][0])
                else:
                    break
                j += 1
            out.append({'kind': 'list', 'items': items, 'lines': [l for it in items for l in it['lines']]})
            i = j
            continue
        j, para = i, []
        while j < n and lines[j][1].strip() and not LIST_RE.match(lines[j][1]) and \
                not lines[j][1].strip().startswith(('|', '>', '```', '#', '$$')):
            para.append((lines[j][0], lines[j][1]))
            j += 1
        out.append({'kind': 'para', 'text': [t for _, t in para], 'lines': [l for l, _ in para]})
        i = j
    return out


def _item_html(texts):
    parts, buf = [], []
    for t in texts:
        if t.startswith('$$'):
            if buf:
                parts.append(inline(' '.join(buf)))
                buf = []
            parts.append(f'<span class="dm">{tex(t.strip("$").strip())}</span>')
        else:
            buf.append(t)
    if buf:
        parts.append(inline(' '.join(buf)))
    return ' '.join(parts)


def list_html(items):
    out, stack = [], []  # stack of (indent, tag)
    for it in items:
        tag = 'ol' if it['ordered'] else 'ul'
        while stack and it['indent'] < stack[-1][0]:
            out.append(f'</li></{stack.pop()[1]}>')
        if not stack or it['indent'] > stack[-1][0]:
            start = ''
            if tag == 'ol':
                num = int(it['num'].rstrip('.'))
                start = f' start="{num}"' if num != 1 else ''
            out.append(f'<{tag}{start}>')
            stack.append((it['indent'], tag))
        else:
            out.append('</li>')
        out.append('<li>' + _item_html(it['text']))
    while stack:
        out.append(f'</li></{stack.pop()[1]}>')
    return ''.join(out)


def table_html(header, rows):
    th = ''.join(f'<th scope="col">{inline(h)}</th>' for h in header)
    trs = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells) + '</tr>' for _, cells in rows)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def block_html(b):
    k = b['kind']
    if k == 'para':
        txt = b['text']
        joined = ''
        for t in txt:
            joined += inline(t.rstrip()) + ('<br>' if t.endswith('  ') else ' ')
        return f'<p>{joined.strip().removesuffix("<br>")}</p>'
    if k == 'list':
        return list_html(b['items'])
    if k == 'table':
        return table_html(b['header'], b['rows'])
    if k == 'quote':
        inner = ''.join(block_html(x) for x in blocks(b['inner']))
        return f'<blockquote>{inner}</blockquote>'
    if k == 'code':
        return f'<pre><code>{html.escape(b["text"])}</code></pre>'
    if k == 'math':
        return f'<p class="dm">{tex(b["text"])}</p>'
    if k == 'heading':
        return f'<h5>{inline(b["text"])}</h5>'
    return ''


def render(bs):
    return ''.join(block_html(b) for b in bs if b['kind'] != 'hr')


# ---------------------------------------------------------------- sections

def sections(path):
    """Split a Markdown file into heading sections with numbered lines."""
    lines = open(path, encoding='utf-8').read().split('\n')
    secs, cur = [], {'level': 0, 'title': '', 'line': 0, 'body': []}
    for no, text in enumerate(lines, 1):
        m = re.match(r'^(#{1,6})\s+(.*)$', text)
        if m:
            secs.append(cur)
            cur = {'level': len(m[1]), 'title': m[2].strip(), 'line': no, 'body': []}
        else:
            cur['body'].append((no, text))
    secs.append(cur)
    for s in secs:
        s['blocks'] = blocks(s['body'])
    return secs, lines
