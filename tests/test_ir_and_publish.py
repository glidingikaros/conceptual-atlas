"""End-to-end tests for Conceptual Atlas IR v1, Theory Pack P3 gate, and plain-web/v1 publishing."""
import json
import tempfile
import unittest
from pathlib import Path

from engine.adapters.cognitive import compile_cognitive
from engine.adapters.interests import compile_interests
from engine.adapters.thinkers import compile_thinkers
from engine.ir import ROOT, validate_ir
from engine.publish import publish_one
from engine.theory_pack import compile_theory_pack


class TestUnifiedIR(unittest.TestCase):
    def test_freud_full_multi_chapter_pack_strict(self):
        doc = compile_theory_pack(ROOT / 'corpora/freud')
        errs = validate_ir(doc, strict_coverage=True, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['eras']), 7)
        self.assertEqual(len(doc['strata']), 4)
        self.assertEqual(len(doc['classifications']), 4)
        self.assertEqual(len(doc['coverage']['files']), 5)
        self.assertGreaterEqual(len(doc['entities']), 45)
        self.assertGreaterEqual(len(doc['relations']), 60)

    def test_freud_theory_pack_strict(self):
        doc = compile_theory_pack(ROOT / 'corpora/freud-slice/freud-metapsychology-dreams.md')
        errs = validate_ir(doc, strict_coverage=True, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['eras']), 4)
        self.assertEqual(len(doc['strata']), 4)
        self.assertEqual(len(doc['classifications']), 4)
        self.assertIn('stratified_atlas', doc['capabilities']['activated_views'])
        self.assertIn('argumentative_loom', doc['capabilities']['activated_views'])
        self.assertIn('bifocal_studio', doc['capabilities']['activated_views'])
        self.assertIn('multi_dimension', doc['capabilities']['activated_views'])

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

    def test_interests_adapter_live_read(self):
        doc = compile_interests()
        errs = validate_ir(doc, strict_coverage=False, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertIn('domain_map', doc['capabilities']['activated_views'])
        self.assertIn('local_workbench', doc['capabilities']['delivery_modes'])
        self.assertGreater(len(doc['entities']), 50)

    def test_thinkers_adapter_live_read(self):
        doc = compile_thinkers()
        errs = validate_ir(doc, strict_coverage=False, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['classifications']), 8)
        self.assertIn('multi_dimension', doc['capabilities']['activated_views'])

    def test_cognitive_adapter_promoted_corpus(self):
        doc = compile_cognitive(rebuild_extract=False)
        errs = validate_ir(doc, strict_coverage=True, check_jsonschema=True)
        self.assertEqual(errs, [])
        self.assertEqual(len(doc['entities']), 219)
        self.assertIn('argumentative_loom', doc['capabilities']['activated_views'])
        self.assertIn('cognitive', doc['corpus']['plugins'])

    def test_publish_freud_produces_self_contained_html(self):
        out_html, bundle, doc = publish_one('freud-slice')
        self.assertTrue(out_html.exists())
        text = out_html.read_text(encoding='utf-8')
        self.assertIn('id="ca-data"', text)
        self.assertIn('Freudian Psychoanalysis', text)
        self.assertTrue((bundle / 'input.lock.json').exists())
        self.assertGreater(len(doc['entities']), 20)


if __name__ == '__main__':
    unittest.main()
