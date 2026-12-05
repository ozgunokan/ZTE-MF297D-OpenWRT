#!/usr/bin/env python3
"""Install the MF297D per-device RAM target-power profile at boot."""
from pathlib import Path
import argparse
import shutil
import subprocess

def enable(tree):
    integration = Path(__file__).resolve().parents[1]
    for name in ('usr/sbin/mf297d-radio-prepare', 'usr/sbin/mf297d-rf-profile',
                 'usr/sbin/mf297d-rf2g-profile',
                 'etc/init.d/mf297d-radio', 'etc/config/mf297d-rf'):
        dest = tree / 'files' / name
        if name.startswith('etc/config/') and dest.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(integration / 'overlay/files' / name, dest)
        dest.chmod(0o600 if name.startswith('etc/config/') else 0o755)
        if not name.startswith('etc/config/'):
            subprocess.run(['sh', '-n', str(dest)], check=True)
    dest = tree / 'files/etc/sysupgrade.conf'
    lines = dest.read_text().splitlines() if dest.exists() else []
    if '/etc/config/mf297d-rf' not in lines:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(('\n'.join(lines + ['/etc/config/mf297d-rf']) + '\n').encode())
    print('MF297D RF profile installed; per-device calibration retained, no ART writes')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tree', type=Path)
    enable(p.parse_args().tree.resolve())
