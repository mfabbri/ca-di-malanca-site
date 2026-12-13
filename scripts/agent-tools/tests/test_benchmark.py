import argparse
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import benchmark as b

FIXTURE=Path(__file__).parent/'fixtures/synthetic-usage.jsonl'
SID='12345678-1234-1234-1234-123456789abc'
class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.base=Path(self.tmp.name)
        self.log=self.base/'test.jsonl';shutil.copyfile(FIXTURE,self.log)
        self.args=argparse.Namespace(turn=1,task='roadmap',variant='v22',client='synthetic',daemon='on',model='gpt-fixture',effort='low',duration=13,review='pass')
    def record(self): return b.build_record(self.log,SID,self.args)
    def test_reconciled_turn_not_session(self):
        r=self.record();self.assertEqual(r['metrics']['total_tokens'],705);self.assertEqual(r['metrics']['uncached_input_tokens'],280);self.assertEqual(r['calls'],3)
        s=json.dumps(r);self.assertNotIn(SID,s);self.assertNotIn(str(self.log),s)
    def test_wrong_model(self):
        self.args.model='gpt-other-fixture'
        with self.assertRaises(ValueError):self.record()
    def test_incomplete(self):
        lines=[l for l in self.log.read_text().splitlines() if json.loads(l).get('payload',{}).get('type')!='task_complete']
        self.log.write_text('\n'.join(lines)+'\n')
        with self.assertRaises(ValueError):self.record()
    def test_unreconciled(self):
        lines=self.log.read_text().splitlines();i=next(i for i,l in enumerate(lines) if json.loads(l).get('payload',{}).get('type')=='token_count')
        e=json.loads(lines[i]);e['payload']['info']['total_token_usage']['total_tokens']+=1;lines[i]=json.dumps(e);self.log.write_text('\n'.join(lines)+'\n')
        with self.assertRaises(ValueError):self.record()
    def test_exact_session_lookup(self):
        f=self.base/'sessions'/'2026';f.mkdir(parents=True);p=f/f'rollout-2026-01-01T00-00-00-{SID}.jsonl';shutil.copyfile(self.log,p)
        self.assertEqual(b.locate(SID,self.base)[0],p)
        shutil.copyfile(self.log,f/f'rollout-2026-01-02T00-00-00-{SID}.jsonl')
        with self.assertRaises(ValueError):b.locate(SID,self.base)
    def test_registry_duplicate(self):
        p=self.base/'metrics.json';r=self.record();b.register(p,r);before=p.read_bytes()
        with self.assertRaises(ValueError):b.register(p,r)
        self.assertEqual(before,p.read_bytes());self.assertEqual(len(b.load(p)['runs']),1)
    def test_registry_lock(self):
        p=self.base/'metrics.json';p.with_suffix('.json.lock').touch()
        with self.assertRaises(OSError):b.register(p,self.record())
        self.assertFalse(p.exists())
    def test_registry_outside_git_and_webroot(self):
        repo=self.base/'repo';repo.mkdir();(repo/'.git').mkdir()
        with self.assertRaises(ValueError):b.private_registry(repo/'metrics.json',repo)
        with self.assertRaises(ValueError):b.private_registry(self.base/'htdocs'/'metrics.json',repo)
        self.assertEqual(b.private_registry(self.base/'private'/'metrics.json',repo),self.base/'private'/'metrics.json')
    def test_median_review_and_group(self):
        rows=[]
        for i,v in enumerate([10,20,90,100]):
            r=self.record();r['run_key']=f'{i:064x}';r['metrics']['total_tokens']=v;r['review']='fail' if i==3 else 'pass';rows.append(r)
        g=b.summarize({'runs':rows})['groups'][0];self.assertEqual(g['statistics']['total_tokens'],{'n':3,'median':20,'min':10,'max':90});self.assertEqual(g['failed'],1);self.assertFalse(g['insufficient_repetitions'])
    def test_comparison(self):
        x=self.record();y=copy.deepcopy(x);x['variant']='v21';y['metrics']['total_tokens']=450
        result=b.compare(b.summarize({'runs':[x,y]}),'v21','v22');self.assertTrue(result['insufficient_repetitions']);self.assertEqual(result['median_deltas']['total_tokens']['delta'],-255)
        y['daemon']='off'
        with self.assertRaises(ValueError):b.compare(b.summarize({'runs':[x,y]}),'v21','v22')
    def test_pending_excluded(self):
        r=self.record();r['review']='pending';g=b.summarize({'runs':[r]})['groups'][0];self.assertEqual(g['statistics']['total_tokens']['n'],0);self.assertIsNone(g['statistics']['total_tokens']['median'])
    def test_missing_effort(self):
        text=self.log.read_text().replace('"effort": "low"','"effort": "unknown"');self.log.write_text(text)
        with self.assertRaises(ValueError):self.record()
if __name__=='__main__': unittest.main()
