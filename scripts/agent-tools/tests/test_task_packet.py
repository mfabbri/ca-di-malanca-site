import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import task_packet as t

CURRENT='''# Current

## Prossimo passo

Per la sessione media riprendere [T04](roadmap.md#t04); T06 resta distinto.

## Stato corrente

- T04 parziale, REST 404. Core recuperato.
- Vincolo indipendente: backup sano prima di aggiornamenti.

## Fonti e custodia

Consultare il registro su richiesta.

## Vincoli e metodo di ripresa

Nessuna scrittura senza consenso esplicito.
'''
ROADMAP='''# Roadmap

| ID | Increment | Acceptance | Depends on |
|---|---|---|---|
| T04 | Media | backup, consenso | T03a |
| T06 | Template | verifica | T05 |
| T04a | Altro | test | T04 |

Nessun deploy prima dei gate T07.

## T04 — Media

REST 404; solo staging. Riprendere dopo consenso.

```markdown
## T04 — fake
| T04 | fake |
```

### Criteri T04

Audio e cache.

## Preparazione tema T06 — demo

ALTRO CONTENUTO NON PERTINENTE

## T04a — distinto

Non leggere questo paragrafo.
'''
class PacketTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        (self.root/'.git').mkdir()
        for rel,text in [(t.CURRENT,CURRENT),(t.ROADMAP,ROADMAP),(t.SKILL,'# Skill\nRead only.')]:
            p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
    def extract(self,**kwargs): return t.extract(self.root,**kwargs)
    def test_exact_section_and_gates(self):
        p=self.extract();s=t.render(p)
        self.assertEqual(p['selected_increment'],'T04');self.assertEqual(p['mentioned_in_next_step'],['T04','T06'])
        self.assertIn('backup sano',s);self.assertIn('Nessuna scrittura senza consenso',s);self.assertIn('Nessun deploy prima',s)
        self.assertIn('Audio e cache',s);self.assertNotIn('ALTRO CONTENUTO',s);self.assertNotIn('Non leggere questo paragrafo',s)
        self.assertIn('First mention is not a priority',s)
        self.assertIn('Core recuperato',s)
    def test_explicit_alternate(self):
        p=self.extract(increment='T06');self.assertIn('ALTRO CONTENUTO',p['sources'][-1]['section']['text']);self.assertEqual(p['selection'],'explicit_operator_id')
    def test_exact_suffix(self):
        p=self.extract(increment='T04a');self.assertIn('Non leggere questo',p['sources'][-1]['section']['text']);self.assertNotIn('Audio e cache',p['sources'][-1]['section']['text'])
    def test_dynamic_no_hardcoding(self):
        (self.root/t.CURRENT).write_text(CURRENT.replace('[T04](roadmap.md#t04); T06','[T06](roadmap.md#t06)'),encoding='utf-8')
        self.assertEqual(self.extract()['selected_increment'],'T06')
    def test_duplicate_heading(self):
        (self.root/t.ROADMAP).write_text(ROADMAP+'\n## T04 — ambiguous\n',encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
    def test_work_package_heading_and_compact(self):
        current = CURRENT.replace('## Prossimo passo', '## Prossimo work package').replace('Per la sessione media riprendere [T04](roadmap.md#t04); T06 resta distinto.', '**T04/T06 — work package**')
        (self.root/t.CURRENT).write_text(current,encoding='utf-8')
        full = self.extract()
        self.assertEqual(full['selected_increment'], 'T04')
        compact = self.extract(compact=True)
        rendered = t.render(compact)
        self.assertIn('| T06 | Template', rendered)
        self.assertIn('backup sano', rendered)
        self.assertIn('Nessuna scrittura senza consenso', rendered)
        self.assertIn('Nessun deploy prima', rendered)
        self.assertIn('consultare nel documento originale', rendered)
        self.assertNotIn('Consultare il registro su richiesta.', rendered)
        self.assertNotIn('Audio e cache', rendered)
    def test_status_table_does_not_duplicate_authoritative_row(self):
        (self.root/t.ROADMAP).write_text(ROADMAP+'\n## Stato riconciliato\n| T04 | Parziale | Stato |\n',encoding='utf-8')
        self.assertEqual(self.extract()['selected_increment'], 'T04')
        self.assertIn('backup, consenso',t.render(self.extract(compact=True)))
    def test_duplicate_authoritative_row_still_fails(self):
        (self.root/t.ROADMAP).write_text(ROADMAP.replace('| T06 | Template', '| T04 | Duplicate | test | — |\n| T06 | Template'),encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
    def test_both_next_headings_fail_closed(self):
        (self.root/t.CURRENT).write_text(CURRENT+'\n## Prossimo work package\nT04\n',encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
    def test_missing_next(self):
        (self.root/t.CURRENT).write_text(CURRENT.replace('## Prossimo passo','## Unknown'),encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
    def test_missing_row(self):
        (self.root/t.ROADMAP).write_text(ROADMAP.replace('| T04 | Media | backup, consenso | T03a |',''),encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
    def test_table_only_is_explicit(self):
        (self.root/t.ROADMAP).write_text(ROADMAP.replace('## T04 — Media','## Media'),encoding='utf-8')
        p=self.extract();self.assertIsNone(p['sources'][-1]['section']);self.assertIn('table row only',t.render(p))
    def test_budget_fails_without_partial_packet(self):
        (self.root/t.CURRENT).write_text(CURRENT+'\n'+('x'*4000),encoding='utf-8')
        r=subprocess.run([sys.executable,'-B',str(Path(t.__file__)),'--repo',str(self.root),'--max-chars','2000'],capture_output=True,text=True)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'');self.assertIn('REVIEW_REQUIRED',r.stderr)
    def test_json_and_readonly(self):
        before={p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        r=subprocess.run([sys.executable,'-B',str(Path(t.__file__)),'--repo',str(self.root),'--format','json'],capture_output=True,text=True,check=True,encoding='utf-8')
        self.assertEqual(json.loads(r.stdout)['selected_increment'],'T04')
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
    def test_linked_source(self):
        p=self.root/t.CURRENT;q=self.root/'outside.md';q.write_text(CURRENT,encoding='utf-8');p.unlink()
        try: p.symlink_to(q)
        except OSError: self.skipTest('symlinks unavailable')
        with self.assertRaises(ValueError): self.extract()
    def test_unclosed_fence(self):
        (self.root/t.ROADMAP).write_text(ROADMAP+'\n~~~\n',encoding='utf-8')
        with self.assertRaises(ValueError): self.extract()
if __name__=='__main__': unittest.main()
