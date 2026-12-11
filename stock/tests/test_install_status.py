from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from first_install import installation_status

class Device:
 def __init__(self,args,valid=True):self.args=args;self.valid=valid;self.commands=[]
 def read(self,cmd):
  self.commands.append(cmd)
  if cmd=='cat /proc/cmdline':return self.args.encode()
  if not self.valid:raise RuntimeError('ENV not ready')
  return b'MF297D sysupgrade boot layout ready'

class Status(unittest.TestCase):
 def test_recovery_is_never_reported_as_normal_nand(self):
  d=Device('root=/dev/ram0 mf297d.recovery=1')
  self.assertFalse(installation_status(d)['luci_sysupgrade_ready'])
  self.assertEqual(d.commands,['cat /proc/cmdline'])
 def test_normal_nand_requires_actual_env_check(self):
  self.assertTrue(installation_status(Device('root=/dev/ubiblock0_5'))['luci_sysupgrade_ready'])
  with self.assertRaises(RuntimeError):installation_status(Device('root=/dev/ubiblock0_5',False))
 def test_bootstrap_and_maintenance_are_not_sysupgrade_ready(self):
  for args in ['root=/dev/ram0 mf297d.stock_bootstrap=1','root=/dev/ram0 mf297d.install_stock=2']:
   self.assertFalse(installation_status(Device(args))['luci_sysupgrade_ready'])

if __name__=='__main__':unittest.main()
