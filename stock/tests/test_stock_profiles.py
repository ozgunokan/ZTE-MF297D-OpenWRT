"""B16 support must preserve exact kernel ABI and hardware guards."""
from pathlib import Path
import base64, sys, unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import boot

def manifest():
 return {'format':'MF297D-STOCK-RAM-2','stock_kernel':'4.4.60',
         'bootconfig_sha256':boot.ABI_SHA256,'stock_firmwares':list(boot.STOCK_PROFILES)}

class Device:
 def __init__(self,firmware='CR_TKCTURMF297DV1.0.0B16',kernel='4.4.60',model='MF297D',digest=boot.ABI_SHA256,symbols=None,hardware=True):
  self.identity='\n'.join([kernel,firmware,model,digest+'  /lib/modules/4.4.60/bootconfig.ko'])+'\n'
  self.symbols=boot.SYMBOLS if symbols is None else symbols
  self.hardware=hardware
 def command(self,cmd,timeout=None):
  if cmd.startswith('uname -r;'):return self.identity,0
  if '/proc/kallsyms' in cmd:return ''.join(f'{v:08x} T {n}\n' for n,v in self.symbols.items()),0
  if cmd.startswith('base64 '):
   data='07a00000000001000b11100000001000' if 'nss@' in cmd else '0b01700000001000'
   return base64.b64encode(bytes.fromhex(data) if self.hardware else b'wrong').decode()+'\n',0
  if cmd.startswith('grep "^mf297d_ramboot '):return '',1
  raise AssertionError(cmd)

class Profiles(unittest.TestCase):
 def test_b16_and_b18_both_select_actual_profile(self):
  for firmware,profile in boot.STOCK_PROFILES.items():
   result=boot.verify_stock(Device(firmware=firmware),manifest())
   self.assertEqual(result['stock_firmware'],firmware)
   self.assertEqual(result['stock_profile'],profile)
 def test_legacy_bundle_stays_b18_only(self):
  m=manifest();m.update(format='MF297D-B18-STOCK-RAM-1',stock_firmware='CR_TKCTURMF297DV1.0.0B18')
  self.assertEqual(boot.verify_stock(Device(firmware=m['stock_firmware']),m)['stock_firmware'],m['stock_firmware'])
  with self.assertRaisesRegex(ValueError,'desteklenmeyen stok'):boot.verify_stock(Device(),m)
 def test_unknown_release_rejected(self):
  with self.assertRaisesRegex(ValueError,'B17'):boot.verify_stock(Device(firmware='CR_TKCTURMF297DV1.0.0B17'),manifest())
 def test_bad_kernel_model_hash_report_specific_failure(self):
  for args,error in [({'kernel':'4.4.61'},'Kernel'),({'model':'MF297D1'},'Model'),({'digest':'0'*64},'bootconfig')]:
   with self.subTest(args=args),self.assertRaisesRegex(ValueError,error):boot.verify_stock(Device(**args),manifest())
 def test_symbol_change_rejected(self):
  symbols=dict(boot.SYMBOLS);symbols['soft_restart']+=4
  with self.assertRaisesRegex(ValueError,'soft_restart'):boot.verify_stock(Device(symbols=symbols),manifest())
 def test_hardware_change_rejected(self):
  with self.assertRaisesRegex(ValueError,'donanim'):boot.verify_stock(Device(hardware=False),manifest())
 def test_manifest_cannot_allow_an_arbitrary_abi_or_firmware(self):
  for key,value in [('stock_kernel','4.4.61'),('bootconfig_sha256','0'*64),('stock_firmwares',['CR_TKCTURMF297DV1.0.0B17']),('stock_firmwares','B16'),('stock_firmwares',[]),('stock_firmwares',[16])]:
   m=manifest();m[key]=value
   with self.subTest(key=key,value=value),self.assertRaises(ValueError):boot.manifest_firmwares(m)

if __name__=='__main__':unittest.main()
