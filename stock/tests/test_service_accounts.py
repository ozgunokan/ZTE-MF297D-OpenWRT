from pathlib import Path
import sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_install_bundle import ensure_dnsmasq_account

class Accounts(unittest.TestCase):
 def root(self,directory):
  root=Path(directory);(root/'etc').mkdir()
  (root/'etc/passwd').write_text('root:x:0:0:root:/root:/bin/ash\n')
  (root/'etc/group').write_text('root:x:0:\n')
  (root/'etc/shadow').write_text('root:fixture-locked-value:0:0:99999:7:::\n')
  return root
 def test_add_and_reapply_preserves_root(self):
  with tempfile.TemporaryDirectory() as d:
   root=self.root(d);ensure_dnsmasq_account(root)
   before={p.name:p.read_bytes() for p in (root/'etc').iterdir()}
   ensure_dnsmasq_account(root)
   self.assertEqual(before,{p.name:p.read_bytes() for p in (root/'etc').iterdir()})
   self.assertIn(b'root:fixture-locked-value:',before['shadow'])
   self.assertIn(b'dnsmasq:x:453:453:',before['passwd'])
 def test_conflicting_identity_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   root=self.root(d)
   (root/'etc/group').write_text('root:x:0:\nother:x:453:\n')
   with self.assertRaisesRegex(ValueError,'already assigned'):ensure_dnsmasq_account(root)

if __name__=='__main__':unittest.main()
