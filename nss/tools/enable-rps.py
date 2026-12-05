#!/usr/bin/env python3
"""Fix the MF297D RPS default without relying on early sysctl.d execution."""
from pathlib import Path
import argparse
import shutil
import subprocess
import re

def enable(tree):
    integration=Path(__file__).resolve().parents[1]
    relative='etc/uci-defaults/96-mf297d-rps'
    target=tree/'files'/relative
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(integration/'overlay/files'/relative,target)
    target.chmod(0o755)
    subprocess.run(['sh','-n',str(target)],check=True)
    config=tree/'files/etc/config/nss'
    if not config.exists():
        config.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(integration/'overlay/files/etc/config/nss',config)
    else:
        text=config.read_text()
        # Only migrate the historical default, once. Preserve later opt-outs.
        if 'mf297d_rps_migrated' not in text:
            updated,count=re.subn(r"(?m)^(\s*option\s+enable_rps\s+)[\"']?0[\"']?\s*$",
                                  r"\g<1>'1'",text)
            if count>1:raise ValueError('Multiple enable_rps settings; inspect NSS config')
            if count:
                config.write_bytes(updated.encode())
    print('MF297D RPS default enabled; boot migration and existing post-NSS IRQ helper retained')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('tree',type=Path)
    enable(p.parse_args().tree.resolve())
