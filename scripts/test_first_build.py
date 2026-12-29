"""Exercise the shipped package in isolated recipient roots, without accounts."""
import hashlib
import importlib.util
import tempfile
import unittest
from itertools import product
from pathlib import Path

spec = importlib.util.spec_from_file_location('first_build_forge', Path(__file__).with_name('forge.py'))
forge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(forge)


class FirstBuildTests(unittest.TestCase):
    def test_shipped_blueprint_deploys_without_sources_or_connectors(self):
        area_configs = {'all': {}, 'selected': {'domains': {'30_Projects': 'Studio'}}, 'core': {'domains': {}}}
        for language, (areas, area_config) in product(('es', 'en'), area_configs.items()):
            with self.subTest(language=language, areas=areas), tempfile.TemporaryDirectory(prefix='forge-first-') as folder:
                root = Path(folder).resolve()
                self.assertTrue(root.is_relative_to(Path(tempfile.gettempdir()).resolve()))
                config = {'owner': 'Example Owner', 'entry_language': language,
                          'external_intake': False, **area_config}
                preview = forge.deploy(config, root)
                self.assertFalse(preview['applied'])
                self.assertEqual(list(root.iterdir()), [])
                self.assertTrue(forge.deploy(config, root, apply=True)['applied'])
                verified = forge.verify(root)
                self.assertTrue(verified['pass'], verified)
                self.assertEqual(verified['locally_modified'], [])
                entry = (root / 'EMPIEZA_AQUI.md').read_text(encoding='utf-8')
                self.assertIn('00_System/Skills/MAPA.md', entry)
                self.assertIn('00_System/Skills/os-maintenance/SKILL.md', entry)
                self.assertIn('00_System/Skills/agent-fleet/SKILL.md', entry)
                self.assertIn('](00_System/Playbooks/MAPA.md)', entry)
                for name in ('AGENTS.md', 'MAPA.md'):
                    self.assertIn('](00_System/Playbooks/MAPA.md)', (root / name).read_text(encoding='utf-8'))
                system_map = (root / '00_System/MAPA.md').read_text(encoding='utf-8')
                self.assertIn('](Playbooks/MAPA.md)', system_map)
                catalog = (root / '00_System/Playbooks/MAPA.md').read_text(encoding='utf-8')
                for name in ('CONTEXT', 'INTAKE', 'RESEARCH', 'DECIDE', 'CONTINUE', 'MAINTAIN'):
                    self.assertIn(f']({name}.md)', catalog)
                self.assertTrue((root / '_templates/playbook/PLAYBOOK.md').is_file())
                self.assertEqual((root / '30_Projects').is_dir(), areas in ('all', 'selected'))
                self.assertEqual((root / '60_Travel').is_dir(), areas == 'all')
                fleet = (root / '00_System/Agents/FLEET.md').read_text(encoding='utf-8')
                role_rows = [line for line in fleet.splitlines() if '(operators/' in line]
                self.assertEqual(len(role_rows), 1)
                self.assertTrue(role_rows[0].startswith('| coordinator |'))
                for skill in ('delibera', 'supercriterio', 'os-integrate', 'supplier-correspondence'):
                    self.assertTrue((root / '00_System/Skills' / skill / 'SKILL.md').is_file())
                before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
                self.assertTrue(forge.deploy(config, root, apply=True)['no_op'])
                self.assertEqual(before, {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()})

    def test_language_and_independent_skills(self):
        for language, title in [(None, "Your OS, Alex"), ("es", "Tu OS, Alex")]:
            config = {"owner": "Alex"}
            if language:
                config["entry_language"] = language
            package = forge.render(config)
            self.assertIn(title, package["EMPIEZA_AQUI.md"].decode())
            for name in ("supercriterio", "os-integrate", "yokoten", "os-maintenance"):
                base = "00_System/Skills/" + name + "/"
                source = Path(forge.FACTORY) / "assets/blueprint" / base
                for item in ("SKILL.md", "README.md"):
                    self.assertEqual(package[base + item], (source / item).read_bytes())
                self.assertIn(name + "/SKILL.md", package["00_System/Skills/MAPA.md"].decode())

    def test_first_task_and_owner_edits_survive_redeployment(self):
        with tempfile.TemporaryDirectory(prefix='forge-first-') as folder:
            root = Path(folder).resolve()
            self.assertTrue(root.is_relative_to(Path(tempfile.gettempdir()).resolve()))
            source = root / 'Sources' / 'plan.txt'
            source.parent.mkdir()
            source.write_bytes(b'Owner supplied original.\n')
            original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            config = {'owner': 'Example Owner', 'external_intake': False}
            self.assertTrue(forge.deploy(config, root, apply=True)['applied'])
            result = root / '30_Projects' / 'first-result.md'
            result.write_text('# First result\n\nSource: [plan](../Sources/plan.txt).\n', encoding='utf-8')
            domain = root / '30_Projects' / 'MAPA.md'
            domain.write_text(domain.read_text(encoding='utf-8') + '\n[First result](first-result.md)\n', encoding='utf-8')
            catalog = root / '00_System/Playbooks/MAPA.md'
            catalog.write_text(catalog.read_text(encoding='utf-8') + '\nUse the project map for local decisions.\n',
                               encoding='utf-8')
            saved_result, saved_map, saved_catalog = result.read_bytes(), domain.read_bytes(), catalog.read_bytes()
            self.assertTrue(forge.deploy(config, root, apply=True)['no_op'])
            self.assertEqual(result.read_bytes(), saved_result)
            self.assertEqual(domain.read_bytes(), saved_map)
            self.assertEqual(catalog.read_bytes(), saved_catalog)
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), original_hash)
            verified = forge.verify(root)
            self.assertTrue(verified['pass'], verified)
            self.assertIn('30_Projects/MAPA.md', verified['locally_modified'])
            self.assertIn('00_System/Playbooks/MAPA.md', verified['locally_modified'])

    def test_selected_domains_keep_matching_routes_and_a_personalized_entry(self):
        with tempfile.TemporaryDirectory(prefix='forge-first-') as folder:
            root = Path(folder).resolve()
            config = {
                'owner': 'Example Owner',
                'domains': {'30_Projects': 'Studio'},
                'append': {'EMPIEZA_AQUI.md': '[Studio](30_Projects/MAPA.md)'},
            }
            self.assertTrue(forge.deploy(config, root, apply=True)['applied'])
            self.assertFalse((root / '60_Travel').exists())
            routes = (root / 'MAPA.md').read_text(encoding='utf-8')
            self.assertIn('[Studio](30_Projects/MAPA.md)', routes)
            self.assertNotIn('60_Travel', routes)
            self.assertTrue((root / '30_Projects/MAPA.md').read_text(encoding='utf-8').startswith('# Studio\n'))
            self.assertIn('[Studio]', (root / 'EMPIEZA_AQUI.md').read_text(encoding='utf-8'))
            verified = forge.verify(root)
            self.assertTrue(verified['pass'], verified)
            self.assertTrue(forge.deploy(config, root, apply=True)['no_op'])


if __name__ == '__main__':
    unittest.main()
