"""End-to-end workspace, interrupted write, routing and search tests."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import forge
import search_extracted

COMPANY = {
    "owner": "Forma Studio", "workspace_type": "company",
    "areas": [
        {"path": "Design office/Live jobs", "label": "Projects", "purpose": "Design and approvals",
         "projects": [{"path": "River Pavilion", "owner": "Lead architect",
                       "outcome": "Prepare the review", "routes": {"deliverables": "Issued plans"}}]},
        {"path": "Finanzas", "label": "Finance", "purpose": "Company accounts"}
    ]
}


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='workspace-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / 'Design office/Live jobs/River Pavilion'

    def read(self, p):
        return (self.root / p).read_text(encoding='utf-8')

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def test_company_adapts_to_existing_tree(self):
        source = self.project / 'Issued plans/approved.md'
        source.parent.mkdir(parents=True)
        source.write_bytes(b'Owner material')
        before = self.snapshot()
        self.assertFalse(forge.deploy(COMPANY, self.root)['applied'])
        self.assertEqual(before, self.snapshot())
        self.assertTrue(forge.deploy(COMPANY, self.root, True)['applied'])
        self.assertEqual(source.read_bytes(), b'Owner material')
        self.assertIn('Design%20office/Live%20jobs/MAPA.md', self.read('MAPA.md'))
        self.assertIn('River%20Pavilion/MAPA.md', self.read('Design office/Live jobs/MAPA.md'))
        self.assertIn('Issued plans/', self.read(self.project / 'CONTEXT.md'))
        self.assertNotIn('Deliverables/', self.read(self.project / 'CONTEXT.md'))
        self.assertIn('AGENTS.md', self.read('CLAUDE.md'))
        self.assertIn('CONTEXT.md', self.read('AGENTS.md'))
        self.assertIn('Company', self.read('00_System/Identity/PROFILE.md'))
        self.assertFalse(any((self.root / key).exists() for key in forge.STARTER_DOMAINS))
        self.assertTrue(forge.verify(self.root)['pass'])
        self.assertTrue(forge.deploy(COMPANY, self.root, True)['no_op'])
        (self.project / 'MAPA.md').write_bytes(b'[Bad](missing.md)')
        self.assertFalse(forge.verify(self.root)['pass'])

    def test_company_language_and_documents(self):
        cfg = dict(COMPANY, entry_language='es')
        out = forge.render(cfg)
        self.assertIn('empresa', out['EMPIEZA_AQUI.md'].decode().lower())
        self.assertIn('company', forge.render(COMPANY)['EMPIEZA_AQUI.md'].decode().lower())
        self.assertIn('Decisions.md', out['Design office/Live jobs/River Pavilion/CONTEXT.md'].decode())
        self.assertIn('_agents/checkpoints/', out['Design office/Live jobs/River Pavilion/CONTEXT.md'].decode())
        self.assertIn('Deliverables/', forge.render({'owner': 'A'})['_templates/project/CONTEXT.md'].decode())

    def test_rejects_ambiguous_or_unsafe_areas_before_writing(self):
        bad = [{'workspace_type': 'other'}, {'areas': []}, {'domains': {}},
               {'areas': [COMPANY['areas'][0], dict(COMPANY['areas'][0], path='design office/LIVE jobs')]},
               {'areas': [dict(COMPANY['areas'][0], projects=[{'path':'A', 'routes':{'drafts':'deliverables'}}])]}]
        bad += [{'areas': [dict(COMPANY['areas'][0], path=n)]}
                for n in ('../outside', '/root', 'C:/old', '00_System/data', 'a//b', 'A/../B', 'file.md/CON', '_meta')]
        for change in bad:
            with self.subTest(change=change), self.assertRaises(ValueError):
                forge.deploy(dict(COMPANY, **change), self.root, True)
        self.assertFalse(self.snapshot())

    def test_existing_controls_not_replaced(self):
        self.project.mkdir(parents=True)
        (self.project / 'MAPA.md').write_bytes(b'Owner map')
        before = self.snapshot()
        result = forge.deploy(COMPANY, self.root, True)
        self.assertFalse(result['applied'])
        self.assertIn('Design office/Live jobs/River Pavilion/MAPA.md', result['conflicts'])
        self.assertEqual(before, self.snapshot())

    def test_no_implicit_type_switch(self):
        forge.deploy(COMPANY, self.root, True)
        before = self.snapshot()
        with self.assertRaises(ValueError):
            forge.deploy({'owner': 'Someone'}, self.root, True)
        self.assertEqual(self.snapshot(), before)

    def interrupt(self, config, after=1, after_write=False):
        real = forge.atomic_write
        written = []
        def fail(path, data, *args, **kwargs):
            rel = path.relative_to(self.root).as_posix()
            if rel in expected:
                if len(written) == after:
                    if after_write:
                        real(path, data, *args, **kwargs)
                    raise OSError('simulated interruption')
                written.append(rel)
            return real(path, data, *args, **kwargs)
        expected = forge.render(config)
        with patch.object(forge, 'atomic_write', side_effect=fail), self.assertRaisesRegex(OSError, 'interruption'):
            forge.deploy(config, self.root, True)
        self.assertFalse(forge.verify(self.root)['pass'])
        self.assertTrue(forge.verify(self.root)['incomplete_deployment'])
        return written

    def test_first_build_stops_between_write_and_receipt(self):
        self.interrupt(COMPANY, 3, True)
        before = self.snapshot()
        result = forge.deploy(COMPANY, self.root)
        self.assertTrue(result['resuming'])
        self.assertEqual(before, self.snapshot())
        done = forge.deploy(COMPANY, self.root, True)
        self.assertTrue(done['applied'])
        self.assertEqual(done['verified_files'], len(forge.render(COMPANY)) - 4)
        self.assertTrue(forge.verify(self.root)['pass'])
        self.assertTrue(forge.deploy(COMPANY, self.root, True)['no_op'])

    def test_resume_detects_local_edits_and_different_plan(self):
        written = self.interrupt(COMPANY, 2)
        before = self.snapshot()
        with self.assertRaises(ValueError):
            forge.deploy(dict(COMPANY, entry_language='es'), self.root, True)
        self.assertEqual(before, self.snapshot())
        (self.root / written[0]).write_bytes(b'Local edit')
        before = self.snapshot()
        result = forge.deploy(COMPANY, self.root, True)
        self.assertIn(written[0], result['conflicts'])
        self.assertEqual(before, self.snapshot())

    def test_update_recovers_exact_predecessors(self):
        forge.deploy(COMPANY, self.root, True)
        previous = self.snapshot()
        new = dict(COMPANY, append={'MAPA.md': 'New root', 'AGENTS.md': 'New guide'})
        self.interrupt(new, 1)
        done = forge.deploy(new, self.root, True)
        self.assertTrue(done['applied'])
        self.assertEqual(done['verified_files'], 1)
        for rel in ('MAPA.md', 'AGENTS.md', 'forge-manifest.json'):
            backups = list((self.root / '_archive/forge').glob('*/' + rel))
            self.assertEqual(len(backups), 1)
            original = '_meta/' + rel if rel.endswith('json') else rel
            self.assertEqual(backups[0].read_bytes(), previous[Path(original)])
        self.assertTrue(forge.verify(self.root)['pass'])

    def test_resume_after_final_manifest_commit(self):
        real = forge.atomic_write
        def fail(path, data, *args, **kwargs):
            real(path, data, *args, **kwargs)
            if path.name == 'forge-manifest.json':
                raise OSError('power off')
        with patch.object(forge, 'atomic_write', side_effect=fail), self.assertRaisesRegex(OSError, 'power off'):
            forge.deploy(COMPANY, self.root, True)
        self.assertFalse(forge.verify(self.root)['pass'])
        self.assertTrue(forge.deploy(COMPANY, self.root, True)['applied'])
        self.assertTrue(forge.verify(self.root)['pass'])
        self.assertTrue(forge.deploy(COMPANY, self.root, True)['no_op'])

    def test_diverse_results_and_source_aliases(self):
        sources = []
        for name, content, n in [('draft','a',12), ('final','a',0), ('approval','b',1)]:
            p = self.root / (name + '.md')
            p.write_bytes(content.encode())
            sources.append({'relative_path': p.name, 'content': content+'.jsonl', 'status':'complete',
                            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
            if n:
                (self.root / (content+'.jsonl')).write_bytes(b'{"text": "River Pavilion"}\n'*n)
        (self.root/'draft.md').write_bytes(b'stale')
        manifest = self.root/'manifest.json'
        manifest.write_text(json.dumps({'sources':sources}), encoding='utf-8')
        args = SimpleNamespace(root=self.root, manifest=[manifest], context=5, limit=3, query='river')
        result = io.StringIO()
        with contextlib.redirect_stdout(result):
            search_extracted.run(args)
        out = json.loads(result.getvalue())
        self.assertEqual([h['source_path'] for h in out['hits']], ['draft.md','approval.md','draft.md'])
        self.assertEqual([(s['source_path'],s['source_hash_state']) for s in out['hits'][0]['sources']],
                         [('draft.md','stale'), ('final.md','current')])
        self.assertFalse(out['coverage']['scan_complete'])
        self.assertEqual(out['coverage']['artifacts_scanned'], 2)


    def test_case_is_optional_and_only_written_to_a_fresh_location(self):
        import try_example
        example = self.root / 'Forma Demo'
        created = try_example.create(example, language='es')
        self.assertTrue(created['verified'])
        self.assertIn('empresa', self.read(example / 'EMPIEZA_AQUI.md'))
        case = example / try_example.CASE
        review = self.read(case / 'Deliverables/Facade-review.md')
        self.assertIn('V2', review)
        self.assertIn('Brief/Approval.md', review)
        self.assertIn('Deliverables/Facade-review.md', self.read(case / 'MAPA.md'))
        self.assertIn('Deliverables/Facade-review.md', self.read(example / '_agents/checkpoints/Review.md'))
        self.assertNotIn('River Pavilion', forge.render({'owner': 'Other'})['MAPA.md'].decode())
        before = self.snapshot()
        with self.assertRaises(ValueError):
            try_example.create(example)
        self.assertEqual(before, self.snapshot())

    def test_start_only_omits_the_saved_answer(self):
        import try_example
        new = self.root / 'Exercise'
        try_example.create(new, start_only=True)
        case = new / try_example.CASE
        self.assertTrue((case / 'Brief/Approval.md').is_file())
        self.assertFalse((case / 'Deliverables').exists())
        self.assertFalse((new / '_agents/checkpoints').exists())
        self.assertTrue(forge.verify(new)['pass'])

    def test_interrupted_first_write_resume_has_no_blind_overwrite(self):
        self.interrupt(COMPANY, 0)
        self.assertFalse((self.root / forge.MANIFEST).exists())
        self.assertTrue((self.root / forge.JOURNAL).is_file())
        result = forge.deploy(COMPANY, self.root, True)
        self.assertTrue(result['resuming'])
        self.assertTrue(result['applied'])
        self.assertEqual(result['remaining'], 0)
        self.assertFalse((self.root / forge.JOURNAL).exists())

    def test_unscheduled_copy_of_unwritten_file_is_still_a_conflict(self):
        self.interrupt(COMPANY, 1)
        pending = json.loads(self.read(forge.JOURNAL))
        last = pending['rows'][-1]['path']
        dest = self.root / last
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes(forge.render(COMPANY)[last])
        before = self.snapshot()
        self.assertIn(last, forge.deploy(COMPANY, self.root, True)['conflicts'])
        self.assertEqual(before, self.snapshot())

    def test_preserve_local_work_and_detect_damaged_backup_on_resume(self):
        forge.deploy(COMPANY, self.root, True)
        guide = self.root / 'EMPIEZA_AQUI.md'
        guide.write_bytes(b'Our own local guide')
        new = dict(COMPANY, append={'MAPA.md':'Change 1','AGENTS.md':'Change 2'})
        first = self.interrupt(new, 1)[0]
        pending = json.loads(self.read(forge.JOURNAL))
        backup = self.root / pending['archive'] / first
        self.assertTrue(backup.is_file())
        backup.write_bytes(b'Changed backup')
        before = self.snapshot()
        self.assertIn(first, forge.deploy(new, self.root, True)['conflicts'])
        self.assertEqual(before, self.snapshot())
        self.assertEqual(guide.read_bytes(), b'Our own local guide')

    def test_unrelated_notes_are_not_scanned_as_company_controls(self):
        self.project.mkdir(parents=True)
        (self.project / 'Original.md').write_bytes(b'[Not a generated navigation file](old.md)')
        (self.root / 'client.md').write_bytes(b'[Private](missing.md)')
        forge.deploy(COMPANY, self.root, True)
        self.assertTrue(forge.verify(self.root)['pass'])

    def test_multilingual_custom_project_link_works(self):
        cfg = {'workspace_type':'company', 'owner':'Estudio',
               'areas':[{'path':'Área técnica (二)', 'purpose':'Proyectos', 'projects':[{'path':'Río #3'}]}]}
        self.assertTrue(forge.deploy(cfg, self.root, True)['applied'])
        self.assertTrue((self.root / 'Área técnica (二)/Río #3/CONTEXT.md').is_file())
        self.assertTrue(forge.verify(self.root)['pass'])


    def test_unresolved_parent_segments_normalize_before_containment(self):
        # Reproduce a restricted Windows host on which Path.resolve leaves parent segments.
        raw = self.root / 'os-forge' / '..' / 'Forma-Demo'
        with patch.object(type(raw), 'resolve', lambda self: self):
            self.assertEqual(forge.canonical_path(raw), self.root / 'Forma-Demo')
            with self.assertRaisesRegex(ValueError, 'escapes root'):
                forge.contained(self.root, '../outside')
            with self.assertRaisesRegex(ValueError, 'outside the factory'):
                forge.deploy(COMPANY, forge.FACTORY / '..' / forge.FACTORY.name / 'recipient', True)

    def test_readme_sibling_directory(self):
        import try_example
        (self.root / 'os-forge').mkdir()
        destination = self.root / 'os-forge' / '..' / 'Forma-Demo'
        result = try_example.create(destination)
        self.assertTrue(result['verified'])
        self.assertTrue(forge.verify(self.root / 'Forma-Demo')['pass'])
