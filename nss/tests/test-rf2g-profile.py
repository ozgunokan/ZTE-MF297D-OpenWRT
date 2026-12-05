#!/usr/bin/env python3
"""Check b24's odd length, unchanged calibration regions and invalid input guards."""
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from functools import reduce

def checksum(b):return reduce(int.__xor__,struct.unpack('<65536H',b[:131072]),0)
def fix(b):
    b[10:12]=b'\0\0';struct.pack_into('<H',b,10,checksum(b)^0xffff)
    return b

class ProfileTest(unittest.TestCase):
    def test_odd_board_length_and_regions(self):
        with tempfile.TemporaryDirectory() as directory:
            d=Path(directory)
            subprocess.run(['cc','-Wall','-Wextra','-Werror',str(Path(__file__).resolve().parents[1]/'src/rf_2g_profile.c'),'-o',str(d/'patch')],check=True)
            board=bytearray(131073)
            board[0x45be:0x45c5]=bytes([0x54])*7
            board[0x45c8:0x4686]=bytes(44+i%21 for i in range(190))
            board[0x47be:0x4cb3]=b'Z'*(0x4cb3-0x47be)
            fix(board)
            cal=bytearray(board[:131072]);cal[14:20]=b'\x02\x11\x22\x33\x44\x55';fix(cal)
            (d/'board').write_bytes(board);(d/'cal').write_bytes(cal)
            def run(source='board',other='cal'):
                return subprocess.run([str(d/'patch'),str(d/source),str(d/other),str(d/'outboard'),str(d/'outcal')],capture_output=True)
            self.assertEqual(run().returncode,0)
            for name,old in [('outboard',board),('outcal',cal)]:
                new=(d/name).read_bytes()
                self.assertEqual(len(new),len(old));self.assertEqual(checksum(new),0xffff)
                changed=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
                self.assertEqual(sum(0x45c8<=i<0x4686 for i in changed),190)
                self.assertTrue(all(0x45c8<=i<0x4686 or i in (10,11) for i in changed))
            self.assertEqual((d/'outboard').read_bytes()[-1],0)
            self.assertNotEqual(run().returncode,0)
            (d/'outboard').unlink();(d/'outcal').unlink()
            for target,boost,cck in [('26',28,0x5c),('30',44,0x6c)]:
                result=subprocess.run([str(d/'patch'),str(d/'board'),str(d/'cal'),str(d/'outboard'),str(d/'outcal'),target],capture_output=True)
                self.assertEqual(result.returncode,0)
                for name,old in [('outboard',board),('outcal',cal)]:
                    new=(d/name).read_bytes()
                    self.assertEqual(len(new),len(old));self.assertEqual(checksum(new),0xffff)
                    self.assertEqual(new[0x45be:0x45c5],bytes([cck])*7)
                    self.assertEqual(new[0x45c8:0x4686],bytes(x+boost for x in old[0x45c8:0x4686]))
                    changed=[i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
                    self.assertEqual(sum(0x45be<=i<0x45c5 or 0x45c8<=i<0x4686 for i in changed),197)
                    self.assertTrue(all(0x45be<=i<0x45c5 or 0x45c8<=i<0x4686 or i in (10,11) for i in changed))
                (d/'outboard').unlink();(d/'outcal').unlink()
            bad=subprocess.run([str(d/'patch'),str(d/'board'),str(d/'cal'),str(d/'outboard'),str(d/'outcal'),'31'],capture_output=True)
            self.assertNotEqual(bad.returncode,0);self.assertFalse((d/'outboard').exists())
            board[-1]=1;(d/'bad-tail').write_bytes(board)
            self.assertNotEqual(run('bad-tail').returncode,0)
            self.assertFalse((d/'outboard').exists())
            cal[0x45c8]+=1;fix(cal);(d/'bad-cal').write_bytes(cal)
            self.assertNotEqual(run(other='bad-cal').returncode,0)
            self.assertFalse((d/'outboard').exists())

if __name__=='__main__':unittest.main()
