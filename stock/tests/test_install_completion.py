"""A lost SSH channel must never be mistaken for a completed installation."""
from pathlib import Path
import sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from install import confirm_install_log,run_phase_b_job

class Completion(unittest.TestCase):
 def test_disconnect_after_ubiattach_is_failure(self):
  with self.assertRaisesRegex(RuntimeError,'NOT verified'):
   confirm_install_log(b'kernel.bin: OK\nUBI device number 0\n','b',-1)
 def test_zero_exit_without_proof_is_failure(self):
  with self.assertRaisesRegex(RuntimeError,'NOT verified'):confirm_install_log(b'', 'b',0)
 def test_nonzero_exit_even_with_marker_is_failure(self):
  text=b'Native image verified. Recovery preserved; stock OS removed; rebooting single OpenWrt.\n'
  with self.assertRaisesRegex(RuntimeError,'exit status'):confirm_install_log(text,'b',1)
 def test_completed_reboot_accepts_eof_or_zero(self):
  text=b'Native image verified. Recovery preserved; stock OS removed; rebooting single OpenWrt.\n'
  for rc in [0,-1]:confirm_install_log(text,'b',rc)
 def test_phase_a_needs_its_own_completion_marker(self):
  text=b'Recovery staged. Next: physical RESET boot and verification. Stock OS has NOT been removed.\n'
  confirm_install_log(text,'a',-1)
  with self.assertRaises(RuntimeError):confirm_install_log(text,'b',-1)
 def test_background_job_collects_final_output_before_returning(self):
  class Fake:
   def __init__(self):self.reads=0;self.commands=[]
   def read(self,cmd):
    self.commands.append(cmd)
    if 'phase-b.started' in cmd:return b''
    if cmd.startswith('if test -f'):return b'0\n'
    self.reads+=1
    return b'begin\n' if self.reads==1 else b'begin\nfinished\n'
  d=Fake()
  with tempfile.TemporaryDirectory() as p:
   path=Path(p)/'log'
   self.assertEqual(run_phase_b_job(d,'/tmp/stage',path),0)
   self.assertEqual(path.read_bytes(),b'begin\nfinished\n')
  self.assertIn('trap "" HUP',d.commands[0])
  self.assertIn('set -C',d.commands[0])

if __name__=='__main__':unittest.main()
