import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import uuid
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import work_package_usage as w


class WorkPackageUsageTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
    def log(self,name,identity=None,complete=True,invalid=False):
        p=self.root/name
        m={'input_tokens':100,'cached_input_tokens':40,'output_tokens':10,'reasoning_output_tokens':2,'total_tokens':110}
        if invalid: m['total_tokens']=900
        events=[{'type':'session_meta','payload':{'id':str(identity or uuid.uuid4())}},
                {'type':'event_msg','payload':{'type':'task_started'}},
                {'type':'event_msg','payload':{'type':'token_count','info':{'total_token_usage':m,'last_token_usage':m}}}]
        if complete: events.append({'type':'event_msg','payload':{'type':'task_complete'}})
        p.write_text('\n'.join(json.dumps(e) for e in events)+'\n',encoding='utf-8');return p
    def test_parent_and_worker(self):
        parent=self.log('p');child=self.log('w');r=w.aggregate(parent,[child]);self.assertEqual(r['usage']['total_tokens'],220);self.assertEqual(r['usage']['uncached_input_tokens'],120);self.assertEqual(r['workers'],1);self.assertNotIn(str(self.root),json.dumps(r))
    def test_duplicate_copy_and_identity(self):
        sid=uuid.uuid4();p=self.log('p',sid);q=self.root/'copy';shutil.copyfile(p,q)
        with self.assertRaises(ValueError):w.aggregate(p,[q])
        q=self.log('other',sid)
        with self.assertRaises(ValueError):w.aggregate(p,[q])
    def test_incomplete_or_invalid(self):
        p=self.log('p')
        for q in (self.log('incomplete',complete=False),self.log('invalid',invalid=True)):
            with self.assertRaises(ValueError):w.aggregate(p,[q])
    def test_parent_only(self):
        self.assertEqual(w.aggregate(self.log('p'),[])['usage']['total_tokens'],110)


if __name__=='__main__':unittest.main()
