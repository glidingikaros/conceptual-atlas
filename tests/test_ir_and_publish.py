"""End-to-end tests for Conceptual Atlas IR v1, mdlite, linter, privacy boundary, and plain-web/v1 publishing."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from engine.adapters.cognitive import compile_cognitive
from engine.adapters.epistemic_verifier import DEFAULT_EXP_DIR, _compute_propagation, compile_epistemic_verifier
from engine.adapters.interests import compile_interests
from engine.adapters.products import compile_products
from engine.adapters.thinkers import compile_thinkers
from engine.ir import ROOT, audit_public_privacy, lint_theory_pack, pluralize_kind, validate_ir
from engine.mdlite import render_markdown
from engine.publish import prune_builds, publish_one
from engine.theory_pack import compile_theory_pack

sys.path.insert(0, str(ROOT / 'vendor'))
from tv import products as tv_products, session as tv_session, thinkers as tv_thinkers  # noqa: E402

HAS_INTERESTS = Path(tv_session.LIVE_RECORD).exists() and Path(tv_session.LIVE_COMPANION).exists()
HAS_THINKERS = Path(tv_thinkers.DEFAULT).exists()
HAS_PRODUCTS = Path(tv_products.EXTRACTION).exists() and Path(tv_products.RECORDS).exists()
HAS_EPISTEMIC = DEFAULT_EXP_DIR.exists()
HAS_PERSONAL_LEVERAGE = (ROOT / 'corpora/cognitive-feasibility/visualiser/src/personal_leverage.json').exists()


class TestUnifiedIR(unittest.TestCase):
    def test_freud_full_multi_chapter_pack_strict_and_linter(self):
        doc = compile_theory_pack(ROOT / 'corpora/freud')
        errs = validate_ir(doc, strict_coverage=True, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['eras']), 8)
        self.assertEqual(len(doc['strata']), 4)
        self.assertEqual(len(doc['classifications']), 4)
        self.assertEqual(len(doc['coverage']['files']), 5)
        self.assertGreaterEqual(len(doc['entities']), 55)
        self.assertGreaterEqual(len(doc['relations']), 150)
        lints = lint_theory_pack(doc)
        self.assertEqual(lints, [], f"Expected zero lints on verified Freud pack, got: {lints}")

    def test_linter_catches_structural_advisories(self):
        md = """---
id: lint-demo
title: Lint Demo
kind: theory
---

## Claim A {#a}

```entity
id: a
kind: thesis
title: Claim A
epistemic_role: revision
era: { introduced: 1900 }
citation: "Some Work (1900)"
relations:
  - { rel: presupposes, to: b, era: 1895 }
```

Mentions [[b]] and [[c]].

## Claim B {#b}

```entity
id: b
kind: anomaly
title: Claim B
epistemic_role: anomaly
era: { introduced: 1910 }
relations:
  - { rel: presupposes, to: a, era: 1910 }
```

Cycle back to [[a]].

## Claim C {#c}

```entity
id: c
kind: thesis
title: Claim C
citation: "Other Work (1905), p. 12"
```

Standalone node.
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'lint.md'
            p.write_text(md, encoding='utf-8')
            doc = compile_theory_pack(p)
            codes = {l['code'] for l in lint_theory_pack(doc)}
            self.assertIn('anachronistic_edge', codes)
            self.assertIn('role_edge_mismatch', codes)
            self.assertIn('unbacked_prose_ref', codes)
            self.assertIn('missing_citation', codes)
            self.assertIn('missing_page_locator', codes)
            self.assertIn('load_bearing_cycle', codes)

    def test_mdlite_blockquotes_links_and_footnotes(self):
        md = (
            '## Subheading\n\n'
            '> Primary quote from [Freud SE IV](https://example.org/se4)[^se4] and [[t-wish]].\n\n'
            'Unsafe [A & B](javascript:alert(1)) stripped.\n\n'
            '1. First step\n'
            '2. Second step\n\n'
            '| Col A | Col B |\n'
            '| --- | --- |\n'
            '| Val 1 | Val 2 |\n\n'
            '```yaml\nkey: value\n```\n\n'
            '[^se4]: Standard Edition, Vol. IV, p. 118.'
        )
        html = render_markdown(
            md,
            titles={'t-wish': 'Wish <img src=x onerror=alert(1)>'},
            roles={'t-wish': 'thesis'},
        )
        self.assertIn('<h3>Subheading</h3>', html)
        self.assertIn('<blockquote><p>', html)
        self.assertIn('href="https://example.org/se4"', html)
        self.assertNotIn('javascript:', html)
        self.assertIn('A &amp; B', html)
        self.assertNotIn('&amp;amp;', html)
        self.assertNotIn('<img src=x', html)
        self.assertIn('&lt;img src=x', html)
        self.assertIn('<ol><li>First step</li><li>Second step</li></ol>', html)
        self.assertIn('<table><thead><tr><th>Col A</th>', html)
        self.assertIn('<pre class="dm"><code>key: value</code></pre>', html)
        self.assertIn('class="fn-ref"', html)
        self.assertIn('data-fn="se4"', html)
        self.assertIn('data-fn-id="se4"', html)
        self.assertIn('class="r-footnotes"', html)
        self.assertIn('Standard Edition, Vol. IV, p. 118.', html)
        self.assertIn('data-ref="t-wish"', html)

        # Also verify Cognitive's local mdlite strips javascript: URLs
        import importlib.util
        spec = importlib.util.spec_from_file_location('cog_mdlite', ROOT / 'corpora/cognitive-feasibility/visualiser/mdlite.py')
        cog_md = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cog_md)
        self.assertNotIn('javascript:', cog_md.inline('[click](javascript:alert(1))'))
        self.assertIn('href="https://example.org"', cog_md.inline('[ok](https://example.org)'))

    def test_theory_pack_rejects_unplaced_line_and_dangling_ref(self):
        bad_md = """---
id: bad-pack
title: Bad Pack
kind: theory
---

# Unanchored section

This stray paragraph has no entity owner.

## Real node {#n1}

```entity
id: n1
kind: thesis
title: Real node
```

This references [[nonexistent-node]].
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'bad.md'
            p.write_text(bad_md, encoding='utf-8')
            doc = compile_theory_pack(p)
            errs = validate_ir(doc, strict_coverage=True)
            self.assertTrue(any('Dangling inline [[nonexistent-node]]' in e for e in errs), errs)
            self.assertTrue(any('P3 coverage gap' in e for e in errs), errs)

    @unittest.skipUnless(HAS_INTERESTS, 'private ~/kb/profile/interests.yaml not present')
    def test_interests_adapter_live_read(self):
        doc = compile_interests()
        errs = validate_ir(doc, strict_coverage=False, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertIn('domain_map', doc['capabilities']['activated_views'])
        self.assertIn('local_workbench', doc['capabilities']['delivery_modes'])
        self.assertGreater(len(doc['entities']), 50)

    @unittest.skipUnless(HAS_THINKERS, 'private ~/kb/ thinkers capture not present')
    def test_thinkers_adapter_live_read(self):
        doc = compile_thinkers()
        errs = validate_ir(doc, strict_coverage=False, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['classifications']), 8)
        self.assertIn('multi_dimension', doc['capabilities']['activated_views'])

    def test_cognitive_privacy_boundary(self):
        # Verify extract.py compiles declaratively from chart_constants.json with zero legacy HTMLs
        self.assertEqual(list((ROOT / 'corpora/cognitive-feasibility').glob('*.html')), [])
        pub_doc = compile_cognitive(rebuild_extract=True, include_private=False)
        self.assertEqual(validate_ir(pub_doc, strict_coverage=True, check_jsonschema=True), [])
        self.assertEqual(pub_doc['corpus']['id'], 'cognitive-feasibility')
        self.assertFalse(any(o['id'] == 'personal-leverage-v2' for o in pub_doc['overlays']))
        self.assertFalse(any('personal_leverage' in f.get('src', '') for e in pub_doc['entities'] for f in e.get('facets', [])))
        self.assertFalse(any(e['id'] == 'prof-6' or (e.get('data') or {}).get('is_personal') for e in pub_doc['entities']))
        self.assertFalse(any(r['from'] == 'prof-6' or r['to'] == 'prof-6' for r in pub_doc['relations']))
        self.assertEqual(audit_public_privacy(pub_doc), [])
        if HAS_PERSONAL_LEVERAGE:
            priv_doc = compile_cognitive(rebuild_extract=False, include_private=True)
            self.assertEqual(validate_ir(priv_doc, strict_coverage=True, check_jsonschema=True), [])
            self.assertEqual(priv_doc['corpus']['id'], 'cognitive-feasibility-private')
            self.assertTrue(any(o['id'] == 'personal-leverage-v2' for o in priv_doc['overlays']))
            # Privacy auditor catches private doc leaks
            self.assertTrue(len(audit_public_privacy(priv_doc)) >= 2)
        else:
            # Synthetically verify audit_public_privacy flags personal entities/overlays even on CI
            leaky = {
                'entities': [{'id': 'prof-6', 'data': {'is_personal': True}, 'facets': []}],
                'overlays': [{'id': 'personal-leverage-v2'}],
                'corpus': {'sources': []},
            }
            self.assertTrue(len(audit_public_privacy(leaky)) >= 2)
        with tempfile.TemporaryDirectory() as td:
            out_html, _, _ = publish_one('cognitive-feasibility', out_dir=Path(td) / 'dist', build_dir=Path(td) / 'build')
            html_txt = out_html.read_text(encoding='utf-8')
            self.assertNotIn('/Users/', html_txt)
            self.assertNotIn('.t3/scratch/', html_txt)
            self.assertNotIn('"id":"prof-6"', html_txt)

    def test_products_adapter_and_pluralization(self):
        self.assertEqual(pluralize_kind('Anomaly'), 'Anomalies')
        self.assertEqual(pluralize_kind('Thesis'), 'Theses')
        self.assertEqual(pluralize_kind('Phenomenon'), 'Phenomena')
        if HAS_PRODUCTS:
            doc = compile_products()
            self.assertEqual(validate_ir(doc, strict_coverage=False, check_jsonschema=True), [])
            self.assertIn('domain_map', doc['capabilities']['activated_views'])
            self.assertNotIn('dominator_map', doc['capabilities']['activated_views'])
            plurals = {v['plural'] for v in doc['kinds'].values()}
            self.assertIn('Domain families', plurals)
            self.assertIn('Parts of the answer', plurals)
            self.assertEqual(len(doc['coverage']['files']), len(doc['corpus']['sources']))

    def test_tracked_dist_public_privacy_audit_and_build_pruning(self):
        # Verify committed dist/public/ bundles pass Promise P4 privacy audit
        for slug in ('freud', 'cognitive-feasibility'):
            ir_path = ROOT / 'dist/public' / f'{slug}.corpus.json'
            html_path = ROOT / 'dist/public' / f'{slug}.html'
            self.assertTrue(ir_path.exists() and html_path.exists(), slug)
            doc = json.loads(ir_path.read_text(encoding='utf-8'))
            html_txt = html_path.read_text(encoding='utf-8')
            self.assertEqual(audit_public_privacy(doc, html_txt), [])
            self.assertNotIn('/Users/', html_txt)
            self.assertNotIn('.t3/scratch/', html_txt)
            self.assertNotIn('"id":"prof-6"', html_txt)
        # Rebuttal/counter moves must not propagate along positive support edges
        prop = _compute_propagation([
            {'id': 'm1', 'kind': 'claim', 'main': True, 'consensus': 'preserved', 'supports': None},
            {'id': 'm2', 'kind': 'rebuttal', 'main': False, 'consensus': 'changed', 'supports': 'm1'},
            {'id': 'm3', 'kind': 'reason', 'main': False, 'consensus': 'preserved', 'supports': 'm1'},
        ])
        self.assertEqual(prop['upstream_core_compromised'], [])
        # Verify prune_builds keeps only the latest N bundles per corpus
        with tempfile.TemporaryDirectory() as td:
            bdir = Path(td) / 'prune-test'
            for n in (1, 2, 3, 4):
                (bdir / 'freud' / f'bundle-{n:03d}').mkdir(parents=True)
            (bdir / 'verify').mkdir(parents=True)
            removed = prune_builds(bdir, keep_latest=2, prune_stale_dirs=True)
            self.assertEqual(removed, 3)
            self.assertEqual(sorted(p.name for p in (bdir / 'freud').iterdir()), ['bundle-003', 'bundle-004'])
            self.assertFalse((bdir / 'verify').exists())

    def test_publish_freud_into_temp_dir_never_mutates_dist(self):
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / 'dist'
            build_dir = Path(td) / 'build'
            out_html, bundle, doc = publish_one('freud', out_dir=out_dir, build_dir=build_dir)
            self.assertTrue(out_html.exists())
            self.assertEqual(out_html.parent, out_dir)
            text = out_html.read_text(encoding='utf-8')
            self.assertIn('id="ca-data"', text)
            self.assertIn('Freudian Psychoanalysis', text)
            self.assertIn('dominator_map', doc['capabilities']['activated_views'])
            self.assertIn('CA.views.dominator_map', text)
            self.assertNotIn('/Users/', text)
            self.assertTrue((bundle / 'input.lock.json').exists())
            self.assertGreater(len(doc['entities']), 45)

    @unittest.skipUnless(HAS_EPISTEMIC, 'private stemma experiment dir not present')
    def test_epistemic_verifier_stage_a_read_only_adapter(self):
        doc = compile_epistemic_verifier()
        errs = validate_ir(doc, strict_coverage=False, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertIn('epistemic_verifier', doc['corpus']['plugins'])
        self.assertIn('argumentative_loom', doc['capabilities']['activated_views'])
        self.assertIn('dominator_map', doc['capabilities']['activated_views'])
        self.assertTrue(all(f['format'] == 'html' for e in doc['entities'] for f in e.get('facets', [])))
        self.assertGreater(len(doc['coverage']['files']), 0)
        cls_ids = {c['id'] for c in doc['classifications']}
        for e in doc['entities']:
            for cid in e.get('classifications', []):
                self.assertIn(cid, cls_ids)
        ov = next(o for o in doc['overlays'] if o['id'] == 'epistemic-verification-stage-a')['payload']
        self.assertEqual(len(ov['real_pairs']), 8)
        self.assertEqual(len(ov['synthetic_items']), 100)
        self.assertAlmostEqual(ov['agreement']['kappa'], 0.922, places=2)
        self.assertIn('b', ov['available_arms'])
        # Verify common-function §1 pair carries all 22 draft-reading moves and deterministic propagation
        cf = next(p for p in ov['real_pairs'] if p['id'] == 'R-rev_ace8df90')
        self.assertEqual(len(cf['moves']), 22)
        self.assertGreater(cf['counts']['changed'], 0)
        self.assertEqual(cf['provenance'], 'recoverable')
        # Verify cross-section article-wide dominator edges (thesis warrants + handoff presupposes)
        warrants_to_docs = [r for r in doc['relations'] if r['rel'] == 'warrants' and r['to'].startswith('doc-')]
        handoff_edges = [r for r in doc['relations'] if r['rel'] == 'presupposes' and (r.get('note') or '').startswith('Section handoff')]
        self.assertGreaterEqual(len(warrants_to_docs), 10)
        self.assertGreaterEqual(len(handoff_edges), 10)
        # Verify private publish into temp dir works without touching dist/public/
        with tempfile.TemporaryDirectory() as td:
            out_html, _, _ = publish_one('epistemic-verifier', out_dir=Path(td) / 'dist', build_dir=Path(td) / 'build')
            self.assertTrue(out_html.exists())
            self.assertIn('epistemic-verification-stage-a', out_html.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
