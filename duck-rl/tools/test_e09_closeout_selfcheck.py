#!/usr/bin/env python3
"""Tests for the P7 closeout self-check.

The self-check is a gate: if it is vacuous, the closeout record can drift silently. These tests
run it against the real repository state and then against deliberately mutated documents, to
prove it actually rejects a wrong claim.
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import e09_closeout_selfcheck as sc  # noqa: E402


class TestCloseoutSelfcheck(unittest.TestCase):
    def test_the_real_closeout_passes_every_check(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main()
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("checks passed", buf.getvalue())

    def test_a_wrong_claim_value_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = doc.replace("| episodes_screen | 88 |", "| episodes_screen | 99 |")
        self.assertNotEqual(mutated, doc, "the mutation did not apply")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("every claim matches closeout.json", buf.getvalue())

    def test_a_cited_unarchived_telemetry_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = doc.replace("## 1. 终态", "## 1. 终态\n\nup32 1->0，直立计数佐证。", 1)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("does not cite 'up32'", buf.getvalue())

    def test_a_dropped_claim_id_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = "\n".join(line for line in doc.splitlines()
                            if not line.startswith("| episodes_confirm |"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("every required claim id is in the table", buf.getvalue())

    def test_a_non_finite_float_makes_a_derived_product_not_strict_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.json"
            p.write_text('{"a": NaN}', encoding="utf-8")
            ok, detail = sc._strict_json(p)
        self.assertFalse(ok)
        self.assertIn("Out of range float values", detail)

    def test_the_word_nan_inside_a_string_is_strict_json(self):
        """the re-score's scoring description contains the word NaN -- a substring test
        would reject a perfectly valid file"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.json"
            p.write_text('{"scoring": "a DNF counts as NaN seconds"}', encoding="utf-8")
            ok, detail = sc._strict_json(p)
        self.assertTrue(ok, detail)

    def test_a_missing_derived_product_fails_the_gate_instead_of_crashing_it(self):
        """the gate must report a missing file, not raise out of the whole self-check"""
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "not-there.json"
            ok, detail = sc._strict_json(p)
        self.assertFalse(ok)
        self.assertTrue(detail, "a failure must carry a reason")

    def test_catching_only_value_errors_is_killed(self):
        """reverting the gate to ValueError-only makes it crash on a missing file"""
        import importlib.util
        src = (HERE / "e09_closeout_selfcheck.py").read_text(encoding="utf-8")
        needle = "    except (OSError, ValueError) as exc:"
        self.assertIn(needle, src, "the mutation anchor is missing from the gate")
        mutated = src.replace(needle, "    except ValueError as exc:")
        with tempfile.TemporaryDirectory() as tmp:
            mod_path = Path(tmp) / "mutated_selfcheck.py"
            mod_path.write_text(mutated, encoding="utf-8")
            spec = importlib.util.spec_from_file_location("mutated_selfcheck", mod_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            raised = False
            try:
                mod._strict_json(Path(tmp) / "not-there.json")
            except OSError:
                raised = True
        self.assertTrue(raised, "the mutated gate survived a missing file -- no mutation applied")

    def test_the_strict_json_gate_has_teeth(self):
        """neutering the gate (always true) must change its verdict on a NaN file"""
        import importlib.util
        src = (HERE / "e09_closeout_selfcheck.py").read_text(encoding="utf-8")
        needle = '    except (OSError, ValueError) as exc:\n        return False, str(exc)'
        self.assertIn(needle, src, "the mutation anchor is missing from the gate")
        mutated = src.replace(needle, '    except (OSError, ValueError) as exc:\n        return True, ""')
        with tempfile.TemporaryDirectory() as tmp:
            mod_path = Path(tmp) / "mutated_selfcheck.py"
            mod_path.write_text(mutated, encoding="utf-8")
            spec = importlib.util.spec_from_file_location("mutated_selfcheck", mod_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            bad = Path(tmp) / "bad.json"
            bad.write_text('{"a": NaN}', encoding="utf-8")
            ok, _ = mod._strict_json(bad)
        self.assertTrue(ok, "the mutated gate still rejects the NaN -- the mutation did not apply")

    def test_the_kb_validate_gate_rejects_a_duplicate_ledger_id(self):
        """the 2026-12-12 double-write: a duplicated ledger line must fail _kb_validate"""
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for d in ("scripts/kb", "kb/ontology", "kb/data"):
                (root / d).mkdir(parents=True, exist_ok=True)
            for name in ("validate.py", "refresh_refs.py"):
                shutil.copy(sc.ROOT / "scripts/kb" / name, root / "scripts/kb" / name)
            shutil.copy(sc.ROOT / "kb/ontology/ontology.json", root / "kb/ontology/ontology.json")
            for f in (sc.ROOT / "kb/data").glob("*.jsonl"):
                shutil.copy(f, root / "kb/data" / f.name)
            ok, tail = sc._kb_validate(root / "scripts/kb" / "validate.py")
            self.assertTrue(ok, f"the clean copy must pass the KB gate: {tail}")
            p = root / "kb/data/knowledge.jsonl"
            lines = p.read_text(encoding="utf-8").splitlines()
            lines.append(lines[0])
            p.write_text("\n".join(lines) + "\n", encoding="utf-8")
            ok, tail = sc._kb_validate(root / "scripts/kb" / "validate.py")
            self.assertFalse(ok, "a duplicated ledger id passed the KB gate")
            self.assertNotIn("errors=0", tail)


if __name__ == "__main__":
    unittest.main()
