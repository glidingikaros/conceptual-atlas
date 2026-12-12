"""The knowledge-products domains, read only (scenario S1).

The material is ChatGPT's answer in "Taxonomy And Market Testing" (14 Nov 2026), as the Product
Planning Hub's ingest saved it: `research/chatgpt-taxonomy-market-testing-2026-11-14.extraction.json`
holds every item of the chat, quoted, with its position (24 domain-family rows of five domains in
section 3; six collections and eighteen concepts in section 7).  Each concept's collection is
named on its record in `seed/chat-products.json` ("collection 'Ideas and inquiry'").

What the reader cannot place, and the chat's other items (formats, precedents, prices), are
listed in `not_placed` rather than dropped (promise P3).  Both files are only read.
"""
import hashlib
import json
import os
import re

HUB = os.path.expanduser(os.environ.get('CA_PRODUCTS_DIR', '~/projects/product-hub'))
EXTRACTION = os.path.join(HUB, 'research', 'chatgpt-taxonomy-market-testing-2026-11-14.extraction.json')
RECORDS = os.path.join(HUB, 'seed', 'chat-products.json')

FAMILY_POS = re.compile(r'§3, domain table row (\d+)$')
CONCEPT_POS = re.compile(r'§7, concept table row (\d+)$')
COLLECTION_POS = re.compile(r'§7, collection column$')
COLLECTION_IN_NOTE = re.compile(r"collection '([^']+)'")


def _slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def _read(path):
    with open(path, 'rb') as f:
        raw = f.read()
    return raw, json.loads(raw.decode('utf-8'))


def read(extraction=EXTRACTION, records=RECORDS):
    raw, ex = _read(extraction)
    sources = [{'path': extraction, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}]
    recs = {}
    if records and os.path.exists(records):
        raw2, rl = _read(records)
        sources.append({'path': records, 'sha256': hashlib.sha256(raw2).hexdigest(), 'bytes': len(raw2)})
        recs = {r['id']: r for r in rl}
    nodes, not_placed = [], []
    root_f = {'id': 'families', 'parent': None, 'name': 'Domain families', 'kind': 'shelf', 'fields': {}, 'notes': [
        'Section 3 of the answer: 24 domain families with five starting domains each. ChatGPT: "This map is an '
        'inventory of possibilities. It is not a recommendation to launch 120 products".']}
    root_c = {'id': 'collections', 'parent': None, 'name': 'Product concepts', 'kind': 'shelf', 'fields': {}, 'notes': [
        'Section 7 of the answer: eighteen product concepts in six collections.']}
    nodes += [root_f, root_c]
    collections = {}
    for it in ex.get('items', []):
        pos = it.get('pos', '')
        quote = it.get('quote', '')
        mf = FAMILY_POS.search(pos)
        if mf:
            fam, _, doms = quote.partition(':')
            num, _, title = fam.partition('. ')
            fid = f'F{int(num):02d}'
            nodes.append({'id': fid, 'parent': 'families', 'name': title.strip(), 'kind': 'family', 'number': int(num),
                          'fields': {'Row': f'{num} of 24', 'Quoted': quote}, 'notes': [], 'source': pos})
            for k, d in enumerate([x.strip() for x in doms.split(';') if x.strip()], 1):
                nodes.append({'id': f'{fid}.{k}', 'parent': fid, 'name': d[0].upper() + d[1:], 'kind': 'domain',
                              'fields': {}, 'notes': [], 'source': pos})
            continue
        if COLLECTION_POS.search(pos):
            cid = 'C-' + _slug(quote)
            collections[quote] = cid
            nodes.append({'id': cid, 'parent': 'collections', 'name': quote, 'kind': 'collection',
                          'fields': {}, 'notes': [], 'source': pos})
            continue
        mc = CONCEPT_POS.search(pos)
        if mc:
            title, _, who = quote.partition(' — ')
            rec = recs.get(it.get('record'))
            col = None
            if rec is not None:
                m = COLLECTION_IN_NOTE.search((rec.get('stageEvidence') or {}).get('note', ''))
                col = m.group(1) if m else None
            fields = {'Who wants it': who.strip(), 'Concept': f'{mc.group(1)} of 18'}
            if rec is not None:
                fields['Hub record'] = rec['id']
                if rec.get('pitch'):
                    fields['Pitch'] = rec['pitch']
                if rec.get('stage'):
                    fields['Stage'] = rec['stage']
                if rec.get('nextStep'):
                    fields['Next step'] = rec['nextStep']
            node = {'id': 'P-' + (it.get('record') or _slug(title)), 'parent': None, 'name': title.strip(), 'kind': 'concept',
                    'number': int(mc.group(1)), 'fields': fields, 'notes': [], 'source': pos, '_collection': col}
            nodes.append(node)
            continue
        not_placed.append({'line': it.get('n'), 'text': it.get('what') or quote[:80], 'why': f'not a domain or a concept ({pos})'})
    for node in nodes:
        if node['kind'] == 'concept':
            col = node.pop('_collection')
            if col in collections:
                node['parent'] = collections[col]
                node['fields']['Collection'] = col
            else:
                node['parent'] = 'collections'
                not_placed.append({'line': None, 'text': node['name'],
                                   'why': 'its collection is not named on its hub record; drawn under the concepts as a whole'})
    for node in nodes:
        node['children'] = sum(1 for x in nodes if x['parent'] == node['id'])
    return {
        'id': 'products',
        'title': 'Knowledge-products domains',
        'subtitle': 'ChatGPT, "Taxonomy And Market Testing", 14 November 2026: 24 domain families, 120 domains, '
                    '18 product concepts in 6 collections. The chat names no domain for any concept.',
        'editable': False,
        'sources': sources,
        'kinds': {'shelf': 'Part of the answer', 'family': 'Domain family', 'domain': 'Domain', 'collection': 'Collection',
                  'concept': 'Product concept'},
        'nodes': nodes,
        'lines': [],
        'not_placed': not_placed,
    }


def counts(model):
    k = {}
    for x in model['nodes']:
        k[x['kind']] = k.get(x['kind'], 0) + 1
    return k
