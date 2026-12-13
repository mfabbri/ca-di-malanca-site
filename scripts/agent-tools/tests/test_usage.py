import importlib.util, json, tempfile, unittest
from pathlib import Path
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('usage',P/'usage.py'); u=importlib.util.module_from_spec(spec); spec.loader.exec_module(u)
FIX=Path(__file__).parent/'fixtures/synthetic-usage.jsonl'
class UsageTests(unittest.TestCase):
    def run_events(self, events):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'log';p.write_text(''.join(json.dumps(x)+'\n' for x in events));return u.summarize(p)
    def events(self):return [json.loads(x) for x in FIX.read_text().splitlines()]
    def test_baseline(self):
        r=u.summarize(FIX);self.assertEqual(r['quality'],'reconciled');self.assertEqual(r['calls'],4);self.assertEqual(r['usage']['total_tokens'],1230)
        t=r['turns'][0];self.assertEqual(t['calls'],3);self.assertEqual(t['usage']['total_tokens'],705);self.assertEqual(t['usage']['uncached_input_tokens'],280);self.assertEqual(r['turns'][1]['usage']['total_tokens'],525);self.assertEqual(t['runtime']['model'],'gpt-fixture')
    def test_mirror_fallback(self):
        r=self.run_events([x for x in self.events() if x['type']!='token_usage_record']);self.assertEqual(r['usage']['total_tokens'],1230);self.assertEqual(r['turns'][0]['usage']['total_tokens'],705);self.assertFalse(r['issues'])
    def test_duplicate_ordinal(self):
        es=self.events(); e=next(x for x in es if x['type']=='token_usage_record'); es.insert(es.index(e)+1,e);r=self.run_events(es);self.assertEqual(r['usage']['total_tokens'],1230);self.assertEqual(r['duplicate_events'],1)
    def test_duplicate_new_ordinal(self):
        es=self.events(); e=next(x for x in es if x['type']=='token_usage_record'); duplicate=dict(e,ordinal=900);es.insert(es.index(e)+1,duplicate);r=self.run_events(es);self.assertEqual(r['usage']['total_tokens'],1230);self.assertEqual(r['duplicate_events'],1)
    def test_intermediate_mirror_mismatch(self):
        es=self.events();e=next(x for x in es if x.get('payload',{}).get('type')=='token_count');e['payload']['info']['last_token_usage']['output_tokens']+=1;r=self.run_events(es);self.assertIn('mirror_last_usage_mismatch',r['issues'])
    def test_conflicting_mirror(self):
        es=self.events();e=[x for x in es if x.get('payload',{}).get('type')=='token_count'][-1];e['payload']['info']['total_token_usage']['total_tokens']+=1;r=self.run_events(es);self.assertIn('mirror_total_mismatch',r['issues'])
    def test_no_metrics(self):
        r=self.run_events([{'type':'response_item','payload':{'secret':'never export'}}]);self.assertIsNone(r['usage']['total_tokens']);self.assertEqual(r['quality'],'review_required');self.assertNotIn('secret',json.dumps(r))
    def test_legacy(self):
        r=self.run_events([{'type':'turn.completed','usage':{'input_tokens':10,'cached_input_tokens':5,'output_tokens':2}}]);self.assertEqual(r['usage']['total_tokens'],12);self.assertEqual(r['usage']['uncached_input_tokens'],5);self.assertIsNone(r['usage']['reasoning_output_tokens'])
    def test_missing_counter(self):
        es=self.events(); e=next(x for x in es if x['type']=='token_usage_record');del e['payload']['usage']['cached_input_tokens'];r=self.run_events(es);self.assertIsNone(r['usage']['cached_input_tokens']);self.assertIn('missing_core_metrics',r['issues'])
    def test_no_boundaries(self):
        r=self.run_events([x for x in self.events() if x.get('payload',{}).get('type') not in ('task_started','task_complete')]);self.assertEqual(r['usage']['total_tokens'],1230);self.assertEqual(r['turns'],[]);self.assertIn('turn_boundaries_unknown',r['issues'])
if __name__=='__main__':unittest.main()
