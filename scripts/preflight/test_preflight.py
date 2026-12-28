from datetime import datetime, timezone, timedelta
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from codex_snapshot import normalize
sys.dont_write_bytecode = True

from preflight import check_tasks, open_approved

NOW=datetime(2026,12,28,7,tzinfo=timezone.utc)
KEY="report-v4:review"
def observed(states=(), complete=True, age=0, key=KEY):
    return dict(work_key=key,observed_at=(NOW-timedelta(seconds=age)).isoformat(),
                source="test registry",scope_complete=complete,
                tasks=[dict(id=str(i),work_key=key,status=s) for i,s in enumerate(states)])
class Gates(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base=Path(t.name)
        self.f=self.base/'批准稿 [v4];.txt'
        self.f.write_text('fixed\n',encoding='utf-8')
        self.hash=hashlib.sha256(self.f.read_bytes()).hexdigest()
    def file(self, path=None, sha=None):
        return open_approved(dict(path=path or self.f.name,sha256=sha),self.base)["status"]
    def task(self,e):
        return check_tasks(KEY,e,NOW,120)["status"]
    def test_exact_hash(self):
        self.assertEqual(self.file(sha=self.hash.upper()),"verified")
    def test_no_fingerprint(self):
        self.assertEqual(self.file(),"readable_version_unverified")
    def test_wrong_fingerprint(self):
        self.assertEqual(self.file(sha='1'*64),"digest_mismatch")
    def test_invalid_digest(self):
        self.assertEqual(self.file(sha='false'),"unknown")
    def test_no_fallback_to_draft(self):
        (self.base/'newer-v5.txt').write_text('new')
        self.assertEqual(self.file('missing-v4.txt',self.hash),"not_found_here")
    def test_windows_path_does_not_become_relative(self):
        with patch('preflight.os.name','posix'):
            self.assertEqual(self.file('D:/project/approved.txt',self.hash),"unknown")
    def test_unreadable(self):
        with patch('preflight.os.open',side_effect=PermissionError):
            self.assertEqual(self.file(),"unreadable")
    def test_special_file(self):
        self.assertEqual(self.file(str(self.base)),"not_regular")
        if hasattr(os,'mkfifo'):
            os.mkfifo(self.base/'pipe')
            self.assertEqual(self.file('pipe'),"not_regular")
    def test_symlink(self):
        try: (self.base/'symlink').symlink_to(self.f)
        except OSError: self.skipTest('symlinks not available')
        self.assertEqual(self.file('symlink',self.hash),"unknown")
    def test_active_in_incomplete_scope(self):
        self.assertEqual(self.task(observed(['inProgress'],False)),"active")
    def test_incomplete_terminal_unknown(self):
        self.assertEqual(self.task(observed(['completed'],False)),"unknown")
    def test_complete_terminal_clear(self):
        self.assertEqual(self.task(observed(['completed','failed'])),"no_active_observed")
    def test_empty_and_age_limits(self):
        self.assertEqual(self.task(observed([],True,120)),"no_active_observed")
        for age in (121,-1):
            self.assertEqual(self.task(observed([],True,age)),"unknown")
    def test_stale_active_is_not_claimed_live(self):
        r=check_tasks(KEY,observed(['running'],age=999),NOW,120)
        self.assertEqual((r['status'],r['last_seen_active_ids']),('unknown',['0']))
    def test_wrong_scope_or_unknown_status(self):
        for e in (None, observed(['running'],key='other'),observed(['wonky'])):
            self.assertEqual(self.task(e),"unknown")
    def test_conflicting_task_rows_do_not_hide_active(self):
        e=observed(['running','completed'])
        e['tasks'][1]['id']='0'
        self.assertEqual(self.task(e),"active")
    def test_row_mismatch_cannot_clear(self):
        e=observed(['completed'])
        e['tasks'][0]['work_key']='typo'
        self.assertEqual(self.task(e),"unknown")
    def test_codex_exact_only(self):
        b={'work_key':KEY,'thread_id':'T'}
        c={'observed_at':NOW.isoformat(),'response':{'threadId':'T','latestTurn':{'id':'turn','status':'completed'}}}
        self.assertEqual(self.task(normalize(b,c)),'unknown')
        c['response']['latestTurn']['status']='inProgress'
        self.assertEqual(self.task(normalize(b,c)),'active')
        c['response']['threadId']='other'
        with self.assertRaises(ValueError): normalize(b,c)
    def test_cli_read_only(self):
        p=subprocess.run([sys.executable,'preflight.py','examples/manifest.json','--tasks',
            'examples/tasks-complete-scope.json','--fixture-as-of','2026-12-28T07:00:20Z'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn('"mode": "fixture"',p.stdout)
        self.assertIn('"launched_task": false',p.stdout)

if __name__=='__main__':
    unittest.main(verbosity=2)
