#!/usr/bin/env python3
"""Native helper checks: retain calibration bytes; reject malformed inputs."""
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from functools import reduce

ROOT = Path(__file__).resolve().parents[1]
def checksum(b):
    return reduce(int.__xor__, struct.unpack('<65536H', b), 0)
def fix(b):
    b[10:12] = b'\0\0'
    struct.pack_into('<H', b, 10, checksum(b) ^ 0xffff)
    return b

class ProfileTest(unittest.TestCase):
    def test_patch_and_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            exe = d / 'patch'
            subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', '-O2',
                            str(ROOT/'src/rf_profile.c'), '-o', str(exe)], check=True)
            board = bytearray(131072)
            board[0x47be:0x47be+1080] = bytes(1 + i % 62 for i in range(1080))
            board[0xce00:0xdf6c] = b'Q' * (0xdf6c-0xce00)
            fix(board)
            cal = bytearray(board)
            cal[14:20] = b'\x02\x11\x22\x33\x44\x55'
            fix(cal)
            (d/'board').write_bytes(board)
            (d/'cal').write_bytes(cal)
            def run(a='board', b='cal'):
                return subprocess.run([str(exe), str(d/a), str(d/b),
                                       str(d/'outboard'), str(d/'outcal')],
                                      capture_output=True)
            self.assertEqual(run().returncode, 0)
            for original, name in [(board, 'outboard'), (cal, 'outcal')]:
                patched = (d/name).read_bytes()
                self.assertEqual(checksum(patched), 0xffff)
                changed = [i for i, (a,b) in enumerate(zip(original, patched)) if a != b]
                self.assertEqual(sum(0x47be <= i < 0x4cb2 for i in changed), 1080)
                self.assertTrue(all(0x47be <= i < 0x4cb2 or i in (10,11) for i in changed))
                self.assertEqual(patched[14:20], original[14:20])
                self.assertEqual(patched[0xce00:0xdf6c], original[0xce00:0xdf6c])
            self.assertNotEqual(run().returncode, 0)  # No overwrite/double application.
            (d/'outboard').unlink()
            (d/'outcal').unlink()
            bad = bytearray(cal)
            bad[0x47be] ^= 1
            (d/'badcal').write_bytes(fix(bad))
            self.assertNotEqual(run(b='badcal').returncode, 0)
            self.assertFalse((d/'outboard').exists())
            (d/'short').write_bytes(board[:-1])
            self.assertNotEqual(run(a='short').returncode, 0)
            bad = bytearray(board)
            bad[23] ^= 1
            (d/'badchecksum').write_bytes(bad)
            self.assertNotEqual(run(a='badchecksum').returncode, 0)

if __name__ == '__main__':
    unittest.main()
