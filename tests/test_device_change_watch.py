import tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import device_change_watch as d
class WatchTests(unittest.TestCase):
 def test_added_removed_and_changed(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td); (root/'same').write_text('old'); (root/'gone').write_text('gone'); old=d.collect([root]); (root/'same').write_text('new'); (root/'gone').unlink(); (root/'new').write_text('new'); c=d.compare(old,d.collect([root])); self.assertEqual(c,{'added':[root.name+'/new'],'removed':[root.name+'/gone'],'changed':[root.name+'/same']})
 def test_skips_symlink(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td); (p/'real').write_text('data'); (p/'link').symlink_to(p/'real'); self.assertEqual(list(d.collect([p])),[p.name+'/real'])
 def test_metadata_change_detected(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td); f=p/'item'; f.write_text('x'); old=d.collect([p]); f.chmod(0o600); self.assertIn(p.name+'/item',d.compare(old,d.collect([p]))['changed'])
if __name__=='__main__': unittest.main()
