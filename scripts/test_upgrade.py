from pathlib import Path
import tempfile
import unittest
import json
import runpy
import forge

S = "00_System/Skills/"


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.config = {"owner":"River", "domains":{}}

    def test_no_baseline(self):
        with self.assertRaises(ValueError):
            forge.update(self.root, True)

    def test_customizations_and_receipts(self):
        root = self.root
        forge.deploy(self.config, root, True)
        path = root / S / "MAPA.md"
        path.write_bytes(b"my list")
        entry = root / "AGENTS.md"
        entry.write_bytes(b"my instructions")
        new = root / S / "yokoten/SKILL.md"
        new.unlink()
        meta = root / forge.MANIFEST
        data = forge.read_json(meta,{})
        data["files"].pop(S+"yokoten/SKILL.md")
        data["files"][S+"MAPA.md"]["sha256"] = "0"*64
        meta.write_bytes(forge.encoded(data))
        self.assertTrue(forge.update(root,True)["conflicts"])
        self.assertFalse(new.exists())
        self.assertFalse(forge.update(root,False,True)["applied"])
        self.assertFalse(new.exists())
        self.assertTrue(forge.update(root,True,True)["applied"])
        self.assertTrue(new.is_file())
        self.assertEqual(path.read_bytes(), b"my list")
        self.assertEqual(entry.read_bytes(), b"my instructions")
        self.assertTrue(forge.update(root,True)["no_op"])
        check = runpy.run_path(str(root / S / "os-maintenance/check.py"))["check"]
        report = check(root,"AGENTS.md",S+"MAPA.md","AGENTS.md")
        self.assertEqual(report["handoff_bytes"],"different")
        self.assertEqual(report["restore_bytes"],"match")
        self.assertEqual(report["currency"],"unknown")
        new.unlink()
        self.assertIn(S+"yokoten/SKILL.md", check(root)["missing"])
        self.assertTrue(forge.update(root,True)["no_op"])
        self.assertFalse(new.exists())
