"""The interest profile's two parts as text: the fixed reader and the in-place editors.

Copied from taxonomy-visualiser-changed-copy-rev4/impl/parts.py (formalisation revision 4) and
patched for the Mac v1 draft (20 Nov 2026):
  * versions are dotted integers of any length: 1.9 -> 1.10, 1.10 > 1.9, 1.2.3 -> 1.2.4 (vkey/vstr);
  * a trailing `# comment` after a scalar (label, name, tier, id, see_also ...) is not part of it;
  * double-quoted scalars round-trip (backslash and control characters are escaped and read back);
  * G17 (her call for v1): a rename whose companion heading does not hold the record's name
    replaces the heading text after the id; where no heading text can be told apart (an id-only
    bold item, or no block), the record is renamed and a non-blocking warning is given;
  * a line can be removed (kind `unlink`): its see_also reference is taken off the entry;
  * a missing companion reads as a ProfileError, not a crash; inspector helpers (item_fields).

The record part (interests.yaml) is read by a fixed reader written for its shape: `version`,
`updated`, a newest-first `changelog` of version/date/change items, `domains` with a tier holding
`nodes` (`- id: PREFIX.n`, `label:`, optional `see_also: [..]`), `through_lines` (`- id: TL.n`,
`name:`), `anti_interests` (items with no id), and other top-level blocks the picture does not
draw.  The companion part (interests-taxonomy.md) holds a `**Version:**` line, one `## N. ID —
name` section per domain, one block per node (a `### ID name` heading or a `- **ID name**` list
item), the through-lines as the numbered items of the section whose heading names them, and a
newest-first list under `**Changelog**`.

Rule A-G16-1 (G16) defines a block: a heading node's block runs from its `###` line to the next
heading or `---`, less trailing blank lines; a list item's block is its line and its indented
continuation lines; a domain's block is its section; TL.n's block is the n-th numbered item of
the through-lines section.  Rule A-G17-1 (G17): a rename needs the record's old name in the
block's first line, after the id.

An accept edits each part's current text in place (I3: never a regeneration): only the lines her
changes touch, the version, `updated` and one changelog line change.  Standard library only.
"""
import hashlib
import re
from dataclasses import dataclass, field

DRAWN_KEYS = ('tiers', 'default_node_state', 'relevance_gates', 'domains', 'through_lines', 'anti_interests')
ID_NODE = re.compile(r'^[A-Z]+\.\d+$')
ID_DOMAIN = re.compile(r'^[A-Z]+$')
ID_TL = re.compile(r'^TL\.\d+$')
ID_LINE = re.compile(r'^- id:\s*("[^"]*"|\'[^\']*\'|[^\s#]+)\s*(?:#.*)?$')


def mark(cid):
    """Rule A-G14-1: the start of an accept's changelog text, naming its copy (placeholder wording)."""
    return f'taxonomy visualiser accept, copy {cid}: '


def is_mine(change, cid):
    return isinstance(change, str) and change.startswith(mark(cid))


class ProfileError(Exception):
    """A part that does not parse: which file, where and why (R-Read-the-profile-refusal-2)."""

    def __init__(self, part, line, why):
        super().__init__(f'{part} line {line}: {why}')
        self.part, self.line, self.why = part, line, why


def fingerprint(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


_ESC = {'"': '"', '\\': '\\', 'n': '\n', 't': '\t', 'r': '\r', '/': '/', '0': '\0', ' ': ' '}


def _decode_double(body):
    out, i = [], 0
    while i < len(body):
        ch = body[i]
        if ch == '\\' and i + 1 < len(body):
            nx = body[i + 1]
            if nx in _ESC:
                out.append(_ESC[nx])
                i += 2
                continue
            if nx == 'x' and re.fullmatch(r'[0-9a-fA-F]{2}', body[i + 2:i + 4]):
                out.append(chr(int(body[i + 2:i + 4], 16)))
                i += 4
                continue
            if nx == 'u' and re.fullmatch(r'[0-9a-fA-F]{4}', body[i + 2:i + 6]):
                out.append(chr(int(body[i + 2:i + 6], 16)))
                i += 6
                continue
        out.append(ch)
        i += 1
    return ''.join(out)


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
        return _decode_double(v[1:-1]) if v[0] == '"' else v[1:-1].replace("''", "'")
    return v


def value(v):
    """A scalar's value without a trailing YAML comment: a plain scalar ends before ` #`, a quoted
    one at its closing quote (whatever follows it, such as a comment, is not part of it)."""
    v = v.strip()
    if v[:1] in ('"', "'"):
        q, i = v[0], 1
        while i < len(v):
            if q == '"' and v[i] == '\\':
                i += 2
                continue
            if v[i] == q:
                if q == "'" and v[i + 1:i + 2] == "'":
                    i += 2
                    continue
                return unquote(v[:i + 1])
            i += 1
        return unquote(v)
    m = re.search(r'(^|\s)#', v)
    if m:
        v = v[:m.start()].rstrip()
    return v


def comment_of(raw):
    """The trailing ` # comment` of a `key: value` line (with its leading spaces), or ''."""
    m = re.match(r'^(\s*[A-Za-z_][\w-]*:)(.*)$', raw)
    if not m:
        return ''
    rest = m.group(2)
    s = rest.strip()
    if s[:1] in ('"', "'"):
        q, i = s[0], 1
        while i < len(s):
            if q == '"' and s[i] == '\\':
                i += 2
                continue
            if s[i] == q:
                if q == "'" and s[i + 1:i + 2] == "'":
                    i += 2
                    continue
                tail = s[i + 1:]
                mm = re.match(r'^(\s+#.*)$', tail)
                return mm.group(1) if mm else ''
            i += 1
        return ''
    mm = re.search(r'(\s+#.*)$', rest)
    return mm.group(1) if mm else ''


_NUMLIKE = re.compile(r'^[-+]?(\.?\d[\d_]*\.?\d*([eE][-+]?\d+)?|\.inf|\.nan|0x[0-9a-fA-F]+|0o[0-7]+)$', re.I)


def scalar(v):
    """A YAML scalar for a value the tool writes: plain when that is safe, else double-quoted
    with backslash, quote and control characters escaped (read back exactly by unquote)."""
    if v and not re.search(r'[:#\[\]{},&*!|>\'"%@`\\]|^[-?~\s]|\s$', v) \
            and v.lower() not in ('true', 'false', 'null', 'yes', 'no', 'on', 'off', 'y', 'n') \
            and not _NUMLIKE.match(v) and all(ch.isprintable() for ch in v):
        return v
    out = []
    for ch in v:
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\r':
            out.append('\\r')
        elif not ch.isprintable():
            out.append(f'\\x{ord(ch):02x}' if ord(ch) < 256 else f'\\u{ord(ch):04x}' if ord(ch) < 0x10000 else ch)
        else:
            out.append(ch)
    return '"' + ''.join(out) + '"'


def name_problem(name):
    """Why a name cannot be written into both parts as one heading, or None.  A name is one line;
    it cannot hold `**` (the companion's bold) and is not blank."""
    if not isinstance(name, str) or not name.strip():
        return 'the name is empty'
    if any(ch in name for ch in '\n\r  \x85\x0b\x0c'):
        return 'the name is more than one line'
    if '*' in name:
        return 'the name holds * (the companion writes names in **bold**, which a * would break)'
    if name != name.strip():
        return 'the name starts or ends with a space'
    if any(not ch.isprintable() for ch in name):
        return 'the name holds a control character'
    return None


def indent_of(line):
    return len(line) - len(line.lstrip(' '))


# ---------------------------------------------------------------- versions (decision 15)
class VersionError(ValueError):
    """No version given can be read as dotted integers."""


def vparts(v):
    """A version as its integer components: '1.10' -> (1, 10), '1.2.3' -> (1, 2, 3); None when
    it is not dotted integers."""
    s = (v or '').strip() if isinstance(v, str) else ''
    if not re.fullmatch(r'\d+(\.\d+)*', s):
        return None
    return tuple(int(x) for x in s.split('.'))


def vkey(v):
    """A version's sort key, components compared as integers (1.10 > 1.9, 1.10 < 2.0) and trailing
    zeros ignored (1.2 == 1.2.0).  None when it is not dotted integers."""
    p = vparts(v) if isinstance(v, str) else (tuple(v) if v is not None else None)
    if p is None:
        return None
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return tuple(p)


def vstr(t):
    return '.'.join(str(x) for x in t)


def step_version(*versions):
    """Rule A-G15-1: one step above the highest of the versions given.  The step adds one to the
    last component of the highest (1.2 -> 1.3, 1.9 -> 1.10, 1.2.3 -> 1.2.4, 2 -> 2.1); versions that
    are not dotted integers are ignored, and if none can be read VersionError is raised rather
    than starting again from 0.1."""
    ps = [p for p in (vparts(v) for v in versions) if p is not None]
    if not ps:
        raise VersionError(f'no version can be read as dotted numbers: {", ".join(repr(v) for v in versions)}')
    top = max(ps, key=lambda p: (vkey(p), len(p)))
    if len(top) == 1:
        top = top + (0,)
    return vstr(top[:-1] + (top[-1] + 1,))


def version_at_least(a, b):
    """Whether version a is not below version b (both readable)."""
    ka, kb = vkey(a), vkey(b)
    if ka is None or kb is None:
        return ka is not None
    return ka >= kb


# ---------------------------------------------------------------- the record part: reading
@dataclass
class Entry:
    id: str
    parent: object          # a domain id for a node; None for a domain or a through-line
    name: str
    kind: str               # 'domain', 'node' or 'through-line'
    tier: object = None
    line: int = 0           # 0-based index of its `- id:` line
    see_also: tuple = ()


@dataclass
class Record:
    entries: dict           # id -> Entry, in file order
    lines: list             # (from id, to id) for every see_also reference
    version: str
    updated: str
    changelog: list         # dicts with version, date, change, in file order (newest first)
    anti_interests: int
    not_drawn: list         # top-level keys the picture does not draw (I11)
    keys: dict = field(default_factory=dict)   # top-level key -> line index


def parse_list(v, part, n):
    v = v.strip()
    m = re.match(r'^(\[[^\]]*\])\s*(#.*)?$', v)
    if m:
        v = m.group(1)
    if not (v.startswith('[') and v.endswith(']')):
        raise ProfileError(part, n + 1, 'a see_also value is not a [..] list')
    inner = v[1:-1].strip()
    return tuple(unquote(x) for x in inner.split(',') if x.strip()) if inner else ()


def read_record(text, part='interests.yaml'):
    lines = text.split('\n')
    keys, entries, refs, changelog = {}, {}, [], []
    version = updated = None
    anti = 0
    top = None
    dom = node = tl = None
    in_nodes = False
    item = None
    for n, raw in enumerate(lines):
        if '\t' in raw[:indent_of(raw) + 1]:
            raise ProfileError(part, n + 1, 'a tab in the indentation')
        s = raw.rstrip()
        if not s.strip() or s.lstrip().startswith('#'):
            continue
        ind = indent_of(s)
        if ind == 0:
            m = re.match(r'^([A-Za-z_][\w-]*):(.*)$', s)
            if not m:
                raise ProfileError(part, n + 1, 'a top-level line that is not a key')
            top, rest = m.group(1), m.group(2)
            if top in keys:
                raise ProfileError(part, n + 1, f'the key {top} appears twice')
            keys[top] = n
            dom = node = tl = item = None
            in_nodes = False
            if top == 'version':
                version = value(rest)
            elif top == 'updated':
                updated = value(rest)
            continue
        t = s.strip()
        if top == 'changelog':
            m = re.match(r'^- version:(.*)$', t)
            if ind == 2 and m:
                item = {'version': value(m.group(1)), 'date': '', 'change': '', 'line': n}
                changelog.append(item)
            elif ind == 4 and item is not None:
                m = re.match(r'^(date|change):(.*)$', t)
                if m:
                    item[m.group(1)] = value(m.group(2))
        elif top == 'domains':
            m = ID_LINE.match(t)
            if ind == 2:
                if not m:
                    raise ProfileError(part, n + 1, 'a domain item without an id')
                did = value(m.group(1))
                if not ID_DOMAIN.match(did):
                    raise ProfileError(part, n + 1, f'the domain id {did} is not a prefix')
                if did in entries:
                    raise ProfileError(part, n + 1, f'the id {did} names two entries')
                dom = entries[did] = Entry(did, None, '', 'domain', line=n)
                node, in_nodes = None, False
            elif ind == 4 and dom is not None:
                km = re.match(r'^([A-Za-z_][\w-]*):(.*)$', t)
                if km:
                    k, v = km.group(1), km.group(2)
                    in_nodes = k == 'nodes'
                    node = None
                    if k == 'label':
                        dom.name = value(v)
                    elif k == 'tier':
                        dom.tier = value(v)
                    elif k == 'see_also':
                        dom.see_also = parse_list(v, part, n)
            elif ind == 6 and in_nodes and m:
                nid = value(m.group(1))
                if not ID_NODE.match(nid):
                    raise ProfileError(part, n + 1, f'the node id {nid} is not prefix.number')
                if nid in entries:
                    raise ProfileError(part, n + 1, f'the id {nid} names two entries')
                node = entries[nid] = Entry(nid, dom.id, '', 'node', line=n)
            elif ind == 6 and in_nodes and t.startswith('- '):
                raise ProfileError(part, n + 1, 'a node item without an id')
            elif ind == 8 and node is not None:
                km = re.match(r'^(label|see_also):(.*)$', t)
                if km and km.group(1) == 'label':
                    node.name = value(km.group(2))
                elif km:
                    node.see_also = parse_list(km.group(2), part, n)
        elif top == 'through_lines':
            m = ID_LINE.match(t)
            if ind == 2 and m:
                tid = value(m.group(1))
                if not ID_TL.match(tid):
                    raise ProfileError(part, n + 1, f'the through-line id {tid} is not TL.number')
                if tid in entries:
                    raise ProfileError(part, n + 1, f'the id {tid} names two entries')
                tl = entries[tid] = Entry(tid, None, '', 'through-line', line=n)
            elif ind == 4 and tl is not None:
                km = re.match(r'^(name|see_also):(.*)$', t)
                if km and km.group(1) == 'name':
                    tl.name = value(km.group(2))
                elif km:
                    tl.see_also = parse_list(km.group(2), part, n)
        elif top == 'anti_interests':
            if ind == 2 and t.startswith('- '):
                anti += 1
    if 'domains' not in keys:
        raise ProfileError(part, len(lines), 'no domains block')
    if version is None:
        raise ProfileError(part, len(lines), 'no version')
    for e in entries.values():
        for b in e.see_also:
            refs.append((e.id, b))
    for e in entries.values():
        if e.kind == 'node' and e.parent not in entries:
            raise ProfileError(part, e.line + 1, f'{e.id} sits under {e.parent}, which is not a domain')
    not_drawn = [k for k in keys if k not in DRAWN_KEYS]
    return Record(entries, refs, version, updated or '', changelog, anti, not_drawn, keys)


def holds_line(record, line):
    """Rule A-G14-1: the record holds an accept when one changelog item has its version and a
    change text that starts with its copy's mark."""
    return any(c['version'] == line['version'] and is_mine(c['change'], line['cid']) for c in record.changelog)


# ---------------------------------------------------------------- the record part: editing
def block_end(lines, start, ind):
    """Index one past the last non-blank line of the item starting at `start` (indent `ind`)."""
    end = start + 1
    last = start
    while end < len(lines):
        s = lines[end]
        if s.strip() and not s.lstrip().startswith('#') and indent_of(s) <= ind:
            break
        if s.strip():
            last = end
        end += 1
    return last + 1


def find_entry_line(lines, eid):
    pat = re.compile(r'^( *)- id:\s*(?:' + re.escape(eid) + r'|"' + re.escape(eid) + r'"|\'' + re.escape(eid) + r'\')\s*(?:#.*)?$')
    for n, s in enumerate(lines):
        m = pat.match(s)
        if m:
            return n, len(m.group(1))
    return None, None


def domain_nodes_region(lines, did):
    """(index of the domain's `nodes:` line or None, index after the domain's last line)."""
    n, ind = find_entry_line(lines, did)
    if n is None:
        return None, None
    end = block_end(lines, n, ind)
    for k in range(n + 1, end):
        if re.match(r'^    nodes:', lines[k]):
            return k, end
    return None, end


def node_blocks(lines, did):
    """The (start, end) of each node block of a domain, in order (end excludes trailing blanks)."""
    k, end = domain_nodes_region(lines, did)
    if k is None:
        return []
    out = []
    for i in range(k + 1, end):
        if re.match(r'^      - id:\s*\S+\s*(?:#.*)?$', lines[i]):
            out.append((i, block_end(lines, i, 6)))
    return out


def blank_separated(lines, blocks):
    return any(lines[s - 1].strip() == '' for s, _ in blocks[1:]) if len(blocks) > 1 else bool(
        blocks and lines[blocks[0][0] - 1].strip() == '')


def cut(lines, start, end):
    """Remove lines[start:end]; drop one blank line if the cut leaves two together."""
    del lines[start:end]
    if 0 < start < len(lines) and lines[start - 1].strip() == '' and lines[start].strip() == '':
        del lines[start]
    elif start == len(lines) and start > 1 and lines[start - 1].strip() == '' and lines[start - 2].strip() == '':
        del lines[start - 1]


def insert_node(lines, did, block):
    """Put a node block after the last node of a domain, in the form its nodes are separated."""
    blocks = node_blocks(lines, did)
    k, end = domain_nodes_region(lines, did)
    if k is None:
        raise KeyError(did)
    if lines[k].strip() == 'nodes: []':
        lines[k] = '    nodes:'
    if blocks:
        at = blocks[-1][1]
        lines[at:at] = ([''] if blank_separated(lines, blocks) else []) + block
    else:
        lines[k + 1:k + 1] = block


def set_field(lines, start, end, ind, key, value):
    """Replace `key:` among the item's own fields (indent ind); add it as the first field if absent."""
    pat = re.compile(r'^' + ' ' * ind + re.escape(key) + r':')
    for i in range(start + 1, end):
        if pat.match(lines[i]):
            lines[i] = ' ' * ind + f'{key}: {value}' + comment_of(lines[i])   # a trailing comment stays
            return
    lines[start + 1:start + 1] = [' ' * ind + f'{key}: {value}']


def add_see_also(lines, eid, other):
    """Decision 38: the line is a see_also reference on the entry she drew it from; a domain or a
    through-line gains a see_also list the same way.  A reference already held adds nothing."""
    n, ind = find_entry_line(lines, eid)
    end = block_end(lines, n, ind)
    find = ind + 2
    pat = see_also_pattern(find)
    for i in range(n + 1, end):
        m = pat.match(lines[i])
        if m:
            have = [x.strip() for x in m.group(1).split(',') if x.strip()]
            if other not in [unquote(x) for x in have]:
                have.append(other)
            lines[i] = ' ' * find + 'see_also: [' + ', '.join(have) + ']' + (m.group(2) or '')
            return
    at = end
    for i in range(n + 1, end):               # a domain's own fields come before its nodes
        if re.match(r'^' + ' ' * find + r'nodes:', lines[i]):
            at = i
            break
    lines[at:at] = [' ' * find + f'see_also: [{other}]']


def see_also_pattern(ind):
    return re.compile(r'^' + ' ' * ind + r'see_also:\s*\[([^\]]*)\]\s*?(\s+#.*)?$')


def remove_see_also(lines, eid, other):
    """Her removal of a line (kind `unlink`): the reference to `other` is taken off the entry's
    see_also list; a list left empty is removed with its line.  A reference already gone (an
    outside writer took it off first) changes nothing."""
    n, ind = find_entry_line(lines, eid)
    if n is None:
        return
    end = block_end(lines, n, ind)
    find = ind + 2
    pat = see_also_pattern(find)
    for i in range(n + 1, end):
        m = pat.match(lines[i])
        if m:
            have = [x.strip() for x in m.group(1).split(',') if x.strip()]
            keep = [x for x in have if unquote(x) != other]
            if keep == have:
                return
            if keep:
                lines[i] = ' ' * find + 'see_also: [' + ', '.join(keep) + ']' + (m.group(2) or '')
            else:
                del lines[i]
            return


def _float_unsafe(v):
    """A plain `1.10` or `2.0` would be read by a YAML parser as the float 1.1 or 2.0: quote it."""
    try:
        return '.' in v and v.count('.') == 1 and repr(float(v)) != v
    except ValueError:
        return False


def edit_record(text, resolved, version, date, change):
    """Her resolved changes, the version, `updated` and the changelog line, applied in place."""
    lines = text.split('\n')
    for c in resolved:
        k = c['kind']
        if k == 'move':
            n, ind = find_entry_line(lines, c['entry'])
            end = block_end(lines, n, ind)
            block = lines[n:end]
            cut(lines, n, end)
            insert_node(lines, c['to'], block)
        elif k == 'rename':
            n, ind = find_entry_line(lines, c['entry'])
            end = block_end(lines, n, ind)
            key = 'name' if ID_TL.match(c['entry']) else 'label'
            set_field(lines, n, end, ind + 2, key, scalar(c['name']))
        elif k == 'addNode':
            insert_node(lines, c['to'], [f'      - id: {c["entry"]}', f'        label: {scalar(c["name"])}'])
        elif k == 'addDomain':
            start = next(i for i, s in enumerate(lines) if s.startswith('domains:'))
            end = block_end(lines, start, 0)
            sep = [''] if any(lines[i].strip() == '' and lines[i + 1].startswith('  - id:') for i in range(start, end - 1)) else []
            # decision 7: no tier
            lines[end:end] = sep + [f'  - id: {c["entry"]}', f'    label: {scalar(c["name"])}', '    nodes: []']
        elif k == 'draw':
            add_see_also(lines, c['entry'], c['to'])
        elif k == 'unlink':
            remove_see_also(lines, c['entry'], c['to'])
    for i, s in enumerate(lines):
        if s.startswith('version:'):
            q = '"' if '"' in s.split('#')[0] or _float_unsafe(version) else ''
            lines[i] = f'version: {q}{version}{q}' + comment_of(s)
        elif s.startswith('updated:'):
            q = '"' if '"' in s.split('#')[0] else ''
            lines[i] = f'updated: {q}{date}{q}' + comment_of(s)
    start = next((i for i, s in enumerate(lines) if s.startswith('changelog:')), None)
    if start is None:                         # no changelog yet: one is started after the version
        at = next(i for i, s in enumerate(lines) if s.startswith('version:'))
        lines[at + 1:at + 1] = ['changelog:']
        start = at + 1
    first = next((i for i in range(start + 1, len(lines)) if re.match(r'^  - version:', lines[i])), start + 1)
    vq = '"' if first < len(lines) and '"' in lines[first] else ''
    lines[first:first] = [f'  - version: {vq}{version}{vq}', f'    date: {vq}{date}{vq}', f'    change: {scalar(change)}']
    return '\n'.join(lines)


# ---------------------------------------------------------------- the companion part
SECTION = re.compile(r'^## (?:(\d+)\.\s+)?([A-Z]+)(?: — |\.\s+)(.*)$')
HEAD = re.compile(r'^### `?([A-Z]+\.\d+)`?(?: (.*))?$')
ITEM = re.compile(r'^- \*\*`?([A-Z]+\.\d+)`?(?:(?:\s*·\s*|\s+)([^*]*?))?\*\*(.*)$')
BULLET_PLAIN = re.compile(r'^- `([A-Z]+\.\d+)`(?:\s*·\s*|\s+)(.*)$')
PARA_BOLD = re.compile(r'^\*\*`([A-Z]+\.\d+)`(?:\s*·\s*|\s+)([^*]*?)\*\*(.*)$')
TABLE_NODE = re.compile(r'^\|\s*`([A-Z]+\.\d+)`\s*\|\s*([^|]*?)\s*\|(.*)$')
TLITEM = re.compile(r'^(\d+)\. \*\*([^*]*?)\*\*(.*)$')
VERSION_LINE = re.compile(r'^(- \*\*Version:\*\* )(\S+)(?: \(([^)]*)\))?(.*)$')
VERSION_LINE_V3 = re.compile(r'^(\*\*Version )(\S+)(\s*·\s*)([^*]+)(\*\*)(.*)$')
LOG_ITEM = re.compile(r'^- (?:\*\*)?(\S+) \(([^)]*)\)(?::(?:\*\*)?|(?:\*\*)?\s*(?::|—|-))\s*(.*)$')


def bold_name(s):
    """A name as the companion writes it in bold: 'Name.' and 'Name' both read as 'Name'."""
    s = (s or '').strip()
    return s[:-1].rstrip() if s.endswith('.') else s


@dataclass
class Companion:
    entries: dict           # id -> (parent or None or 'TL', name, form)
    version: str
    changelog: list         # dicts with version, date, change


def is_tl_section(line):
    lo = line.lower()
    return line.startswith('## ') and ('through-line' in lo or 'connections across subjects' in lo)


def companion_blocks(lines):
    """Domain sections, node blocks and through-line items: id -> (start, end, form, parent).
    A section's end is where its content ends, before trailing blank lines and a `---` rule."""
    out, sec, tl_sec, n = {}, None, False, 0
    while n < len(lines):
        s = lines[n]
        if s.startswith('## '):
            m = SECTION.match(s)
            sec = m.group(2) if m else None
            tl_sec = is_tl_section(s)
            if m:
                end = n + 1
                while end < len(lines) and not lines[end].startswith('## '):
                    end += 1
                while end - 1 > n and (not lines[end - 1].strip() or lines[end - 1].strip() == '---'):
                    end -= 1
                out[sec] = (n, end, 'section', None)
            n += 1
            continue
        m = HEAD.match(s)
        if m and sec:
            end = n + 1                # to the next heading, rule, or node list item
            while end < len(lines) and not lines[end].startswith('#') and lines[end].strip() != '---' \
                    and not ITEM.match(lines[end]):
                end += 1
            while end - 1 > n and not lines[end - 1].strip():
                end -= 1
            out[m.group(1)] = (n, end, 'heading', sec)
            n = end
            continue
        m = TABLE_NODE.match(s)
        if m:
            eid = m.group(1)
            if eid.startswith('TL.'):
                out[eid] = (n, n + 1, 'tl_table', 'TL')
            else:
                parent_sec = sec or eid.split('.')[0]
                out[eid] = (n, n + 1, 'table', parent_sec)
            n += 1
            continue
        m = ITEM.match(s)
        if m and (sec or m.group(1)):
            end = n + 1
            while end < len(lines) and lines[end].startswith('  ') and lines[end].strip():
                end += 1
            out[m.group(1)] = (n, end, 'item', sec or m.group(1).split('.')[0])
            n = end
            continue
        m = BULLET_PLAIN.match(s)
        if m:
            end = n + 1
            while end < len(lines) and lines[end].startswith('  ') and lines[end].strip():
                end += 1
            out[m.group(1)] = (n, end, 'bullet_plain', sec or m.group(1).split('.')[0])
            n = end
            continue
        m = PARA_BOLD.match(s)
        if m:
            end = n + 1
            out[m.group(1)] = (n, end, 'para_bold', sec or m.group(1).split('.')[0])
            n = end
            continue
        m = TLITEM.match(s)
        if m and tl_sec:
            end = n + 1
            while end < len(lines) and lines[end].startswith('   ') and lines[end].strip():
                end += 1
            out[f'TL.{int(m.group(1))}'] = (n, end, 'tl', 'TL')
            n = end
            continue
        n += 1
    return out


def entry_name(line, form):
    if form == 'section':
        return SECTION.match(line).group(3).strip()
    if form == 'heading':
        return (HEAD.match(line).group(2) or '').strip()
    if form == 'item':
        return bold_name(ITEM.match(line).group(2))
    if form == 'bullet_plain':
        return (BULLET_PLAIN.match(line).group(2) or '').strip()
    if form == 'para_bold':
        return bold_name(PARA_BOLD.match(line).group(2))
    if form in ('table', 'tl_table'):
        return (TABLE_NODE.match(line).group(2) or '').strip()
    return bold_name(TLITEM.match(line).group(2))


def read_companion(text, part='interests-taxonomy.md'):
    if text is None:
        raise ProfileError(part, 0, 'the file is absent')
    lines = text.split('\n')
    blocks = companion_blocks(lines)
    entries = {i: (parent, entry_name(lines[s], form), form) for i, (s, _e, form, parent) in blocks.items()}
    version, log, in_log = None, [], False
    for s in lines:
        m = VERSION_LINE.match(s)
        if m and version is None:
            version = m.group(2)
        elif version is None:
            m3 = VERSION_LINE_V3.match(s)
            if m3:
                version = m3.group(2)
        if s.strip() == '**Changelog**':
            in_log = True
            continue
        if in_log:
            m = LOG_ITEM.match(s)
            if m:
                log.append({'version': m.group(1), 'date': m.group(2), 'change': m.group(3)})
            elif s.startswith('#'):
                in_log = False
    if version is None:
        raise ProfileError(part, 1, 'no version line')
    if not any(s.strip() == '**Changelog**' for s in lines):
        raise ProfileError(part, len(lines), 'no changelog')
    return Companion(entries, version, log)


def companion_holds(comp, line):
    return any(c['version'] == line['version'] and is_mine(c['change'], line['cid']) for c in comp.changelog)


def name_at(line, eid, form):
    """Where an entry's name starts in its block's first line: after its id (or its number)."""
    if form == 'tl':
        return line.index('**') + 2
    at = line.index(eid) + len(eid)
    if line[at:at + 1] == '`':
        at += 1
    return at


def find_name(line, start, name):
    """Where `name` occurs in `line` from `start` as a whole name (no letter or digit just before
    or after it), or -1."""
    for m in re.finditer(re.escape(name), line[start:]):
        a, b = start + m.start(), start + m.end()
        if (a == 0 or not line[a - 1].isalnum()) and (b == len(line) or not line[b].isalnum()):
            return a
    return -1


def rename_plan(blocks, lines, entry, old_name):
    """Where in its block's first line a rename of `entry` writes the new name, as
    (how, start, end, prefix), or None:
      'name'     the record's old name stands there as a whole name after the id (rule A-G17-1):
                 only it is replaced;
      'heading'  it does not, but the heading text after the id can be told apart (a `###`
                 heading, a `## N. ID —` section, a `**ID name**` item, a numbered `**name**`
                 through-line): that whole heading text is replaced, a closing `.` inside the
                 bold kept.  Her v1 call on G17: such a rename is not refused;
      None       no block, or a `**ID**` item whose name runs on unbolded into its prose: the
                 companion cannot take it, the record is renamed and she is warned."""
    if entry not in blocks:
        return None
    s, _e, form, _p = blocks[entry]
    line = lines[s]
    if old_name:
        at = find_name(line, name_at(line, entry, form), old_name)
        if at >= 0:
            return ('name', at, at + len(old_name), '')
    end = len(line.rstrip())
    if form == 'heading':
        m = HEAD.match(line)
        if m.group(2) is None or not m.group(2).strip():
            return ('heading', end, end, ' ')
        return ('heading', m.start(2), end, '')
    if form == 'section':
        m = SECTION.match(line)
        return ('heading', m.start(3), end, '')
    if form in ('item', 'tl', 'para_bold'):
        m = ITEM.match(line) if form == 'item' else (PARA_BOLD.match(line) if form == 'para_bold' else TLITEM.match(line))
        txt = m.group(2)
        if txt is None or not txt.strip():
            return None
        a = m.start(2)
        b = a + len(txt.rstrip())
        if txt.rstrip().endswith('.'):
            b -= 1
        return ('heading', a, b, '')
    if form == 'bullet_plain':
        m = BULLET_PLAIN.match(line)
        return ('heading', m.start(2), end, '')
    if form in ('table', 'tl_table'):
        m = TABLE_NODE.match(line)
        txt = m.group(2)
        if txt is None:
            return None
        return ('heading', m.start(2), m.end(2), '')
    return None


def holds_name(lines, blocks, entry, name):
    """Whether the first line of `entry`'s block holds `name` as a whole name after its id."""
    if entry not in blocks:
        return False
    s, _e, form, _p = blocks[entry]
    return find_name(lines[s], name_at(lines[s], entry, form), name) >= 0


def can_apply(blocks, lines, c, old_name):
    """Rule A-G16-1: whether one of her changes can be written into the companion.  A rename is
    never refused (G17, her v1 call): what the companion cannot take is a warning instead
    (rename_warnings)."""
    k = c['kind']
    if k == 'rename':
        return True
    if k == 'move':
        return c['entry'] in blocks and (c['to'] in blocks or bool(_kids(blocks, c['to'])))
    if k == 'addNode':
        return c['to'] in blocks or bool(_kids(blocks, c['to']))
    return True                                   # an added domain; a drawn or removed line needs no block


LINE_KINDS = ('draw', 'unlink')


def missing_blocks(text, resolved, record_names):
    """F8's precondition: the changes the companion cannot take, by entry id, in order.  A rename's
    old name is the record's name at that point of the accept."""
    lines = text.split('\n')
    names = dict(record_names)
    miss = []
    sim = lines[:]
    for c in resolved:
        if c['kind'] in LINE_KINDS:
            continue
        blocks = companion_blocks(sim)
        if not can_apply(blocks, sim, c, names.get(c['entry'])):
            miss.append(c['entry'] if c['kind'] != 'addNode' else c['to'])
        else:
            sim = _apply_one(sim, c, names.get(c['entry']))
        if c['kind'] in ('rename', 'addNode', 'addDomain'):
            names[c['entry']] = c['name']
    return sorted(set(miss))


def rename_warnings(text, resolved, record_names):
    """The renames the companion cannot take (no block, or no heading text after the id), as
    (id, why), in order: the record is renamed and she is told; nothing is refused."""
    lines = text.split('\n')
    names = dict(record_names)
    out = []
    sim = lines[:]
    for c in resolved:
        if c['kind'] in LINE_KINDS:
            continue
        blocks = companion_blocks(sim)
        if c['kind'] == 'rename' and rename_plan(blocks, sim, c['entry'], names.get(c['entry'])) is None:
            why = ('it has no block in the companion' if c['entry'] not in blocks else
                   'its companion item bolds only the id, so its name cannot be told apart from the prose after it')
            out.append((c['entry'], why))
        elif can_apply(blocks, sim, c, names.get(c['entry'])):
            sim = _apply_one(sim, c, names.get(c['entry']))
        if c['kind'] in ('rename', 'addNode', 'addDomain'):
            names[c['entry']] = c['name']
    seen, uniq = set(), []
    for i, why in out:
        if i not in seen:
            seen.add(i)
            uniq.append((i, why))
    return uniq


def _section_content_end(lines, blocks, did):
    return blocks[did][1]


def _kids(blocks, did):
    return sorted([v for v in blocks.values() if v[3] == did and v[2] in ('heading', 'item', 'table', 'bullet_plain', 'para_bold')])


def _insert(lines, at, block, form, prev_form):
    """Insert a node block at `at`, keeping blank lines around headings."""
    pre = [''] if (form == 'heading' or prev_form == 'heading') and at > 0 and lines[at - 1].strip() else []
    body = list(block)
    while body and not body[-1].strip():
        body.pop()
    post = [''] if form == 'heading' and at < len(lines) and lines[at].strip() else []
    lines[at:at] = pre + body + post


def _apply_one(lines, c, old_name):
    """One of her changes written into the companion lines (assumes can_apply)."""
    lines = lines[:]
    blocks = companion_blocks(lines)
    k = c['kind']
    if k == 'move':
        s, e, form, _p = blocks[c['entry']]
        block = lines[s:e]
        cut(lines, s, e)
        blocks = companion_blocks(lines)
        kids = _kids(blocks, c['to'])
        if kids:
            at, prev = kids[-1][1], kids[-1][2]
        else:
            at, prev = _section_content_end(lines, blocks, c['to']), 'section'
        _insert(lines, at, block, form, prev)
    elif k == 'rename':
        plan = rename_plan(blocks, lines, c['entry'], old_name)
        if plan is not None:
            _how, a, b, pre = plan
            s = blocks[c['entry']][0]
            line = lines[s]
            lines[s] = line[:a] + pre + c['name'] + line[b:]
    elif k == 'addNode':
        kids = _kids(blocks, c['to'])
        form = kids[-1][2] if kids else 'item'     # decision 42; no sibling: a list item (A-G16-1)
        if form == 'heading':
            block = [f'### {c["entry"]} {c["name"]}']
        elif form == 'table':
            block = [f'| `{c["entry"]}` | {c["name"]} | |']
        elif form == 'bullet_plain':
            block = [f'- `{c["entry"]}` · {c["name"]}']
        else:
            block = [f'- **{c["entry"]} {c["name"]}**']
        if kids:
            at, prev = kids[-1][1], kids[-1][2]
        else:
            at, prev = _section_content_end(lines, blocks, c['to']), 'section'
        if form == 'item' and prev == 'section' and at > 0 and lines[at - 1].strip():
            block = [''] + block
        _insert(lines, at, block, form, prev)
    elif k == 'addDomain':                        # decision 7: after the last domain section, no number
        secs = sorted(v for v in blocks.values() if v[2] == 'section')
        if secs:
            last_start = secs[-1][0]
            nxt = next((i for i in range(last_start + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
            ruled = any(lines[i].strip() == '---' for i in range(secs[-1][1], nxt))
            new = [f'## {c["entry"]} — {c["name"]}', ''] + (['---', ''] if ruled else [])
            if nxt == len(lines):
                new = ([''] if lines and lines[-1].strip() else []) + new
            lines[nxt:nxt] = new
        else:
            lines += ['', f'## {c["entry"]} — {c["name"]}', '']
    return lines


def edit_companion(text, resolved, version, date, change, record_names):
    """Her changes applied to the companion as it is (moves, renames, additions; a drawn line only
    through its version and changelog lines).  Returns (new text, ids it could not write)."""
    lines = text.split('\n')
    names = dict(record_names)
    missing = []
    for c in resolved:
        if c['kind'] in LINE_KINDS:
            continue
        blocks = companion_blocks(lines)
        if can_apply(blocks, lines, c, names.get(c['entry'])):
            lines = _apply_one(lines, c, names.get(c['entry']))
        else:
            missing.append(c['entry'] if c['kind'] != 'addNode' else c['to'])
        if c['kind'] in ('rename', 'addNode', 'addDomain'):
            names[c['entry']] = c['name']
    for i, s in enumerate(lines):
        m = VERSION_LINE.match(s)
        if m:
            old = m.group(2)
            new = version if version_at_least(version, old) else old
            lines[i] = f'{m.group(1)}{new} ({date}){m.group(4)}' if m.group(3) is not None else f'{m.group(1)}{new}{m.group(4)}'
            break
        m3 = VERSION_LINE_V3.match(s)
        if m3:
            old = m3.group(2)
            new = version if version_at_least(version, old) else old
            lines[i] = f'{m3.group(1)}{new}{m3.group(3)}{date}{m3.group(5)}{m3.group(6)}'
            break
    at = next(i for i, s in enumerate(lines) if s.strip() == '**Changelog**')
    first = next((i for i in range(at + 1, len(lines)) if LOG_ITEM.match(lines[i])), None)
    if first is None:
        first = at + 1
        while first < len(lines) and not lines[first].strip():
            first += 1
    lines[first:first] = [f'- {version} ({date}): {change}']
    return '\n'.join(lines), sorted(set(missing))


# ---------------------------------------------------------------- for the inspector (read only)
def entry_source(text, eid):
    """An entry's own YAML lines as (1-based first line, text); a domain's stop before its nodes."""
    lines = text.split('\n')
    n, ind = find_entry_line(lines, eid)
    if n is None:
        return None
    end = block_end(lines, n, ind)
    for k in range(n + 1, end):
        if re.match(r'^' + ' ' * (ind + 2) + r'nodes:', lines[k]):
            end = k
            break
    while end > n + 1 and not lines[end - 1].strip():
        end -= 1
    return n + 1, '\n'.join(lines[n:end])


_BLOCK_SCALAR = re.compile(r'^([>|])([-+]?)\s*(#.*)?$')


def item_fields(block_text):
    """The fields of one YAML item as [(key, value)], the value a string or a list of strings:
    plain and quoted scalars, folded (`>`, `>-`) and literal (`|`) blocks, inline `[..]` lists and
    `- ` lists; a nested mapping is given as its dedented text."""
    lines = block_text.split('\n')
    if not lines:
        return []
    first = lines[0]
    ind = indent_of(first)
    fi = ind + 2
    out = []
    m = re.match(r'^\s*- ([A-Za-z_][\w-]*):(.*)$', first)
    if m:
        out.append((m.group(1), value(m.group(2))))
    i = 1
    while i < len(lines):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith('#') or indent_of(raw) != fi:
            i += 1
            continue
        km = re.match(r'^\s*([A-Za-z_][\w-]*):(.*)$', raw)
        if not km:
            i += 1
            continue
        key, rest = km.group(1), km.group(2).strip()
        j = i + 1
        body = []
        while j < len(lines) and (not lines[j].strip() or indent_of(lines[j]) > fi):
            body.append(lines[j])
            j += 1
        while body and not body[-1].strip():
            body.pop()
        bm = _BLOCK_SCALAR.match(rest)
        if bm:
            parts_ = [b.strip() for b in body]
            out.append((key, ('\n' if bm.group(1) == '|' else ' ').join(p for p in parts_ if p or bm.group(1) == '|')))
        elif rest.startswith('['):
            try:
                out.append((key, list(parse_list(rest, 'interests.yaml', i))))
            except ProfileError:
                out.append((key, value(rest)))
        elif rest and not rest.startswith('#'):
            out.append((key, value(rest)))
        elif body and body[0].strip().startswith('- '):
            items, cur = [], None
            li = indent_of(body[0])
            for b in body:
                if not b.strip():
                    continue
                if indent_of(b) == li and b.strip().startswith('- '):
                    if cur is not None:
                        items.append(cur)
                    cur = value(b.strip()[2:])
                elif cur is not None:
                    cur += ' ' + b.strip()
            if cur is not None:
                items.append(cur)
            out.append((key, items))
        else:
            d = min((indent_of(b) for b in body if b.strip()), default=0)
            out.append((key, '\n'.join(b[d:] for b in body)))
        i = j
    return out


def companion_source(text, eid):
    """An entry's companion block as (1-based first line, text), or None; a domain's section is
    given up to its first node block."""
    if text is None:
        return None
    lines = text.split('\n')
    blocks = companion_blocks(lines)
    if eid not in blocks:
        return None
    s, e, form, _p = blocks[eid]
    if form == 'section':
        kids = [v[0] for v in blocks.values() if v[3] == eid and v[2] in ('heading', 'item', 'table', 'bullet_plain', 'para_bold')]
        if kids:
            e = min(kids)
        while e > s + 1 and (not lines[e - 1].strip() or lines[e - 1].strip() == '---'):
            e -= 1
    return s + 1, '\n'.join(lines[s:e])
