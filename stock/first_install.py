"""Run the bundled MF297D first installer without assembling input filenames."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys


def installation_status(device):
    args=device.read('cat /proc/cmdline').decode().split()
    if 'root=/dev/ubiblock0_5' in args:
        device.read('/usr/libexec/mf297d-upgrade-guard --check-env /dev/mtd10ro')
        return {'state':'nand-fit-v1','luci_sysupgrade_ready':True,'message':'Normal NAND OpenWrt ve FIT v1 dogrulandi.'}
    if 'mf297d.recovery=1' in args:
        return {'state':'recovery-ram','luci_sysupgrade_ready':False,'message':'Kurtarma RAM sistemi. LuCI Force Flash kullanmayin. Ilk kurulumun RESET dogrulama ve NAND asamasini/kaydini kontrol edin.'}
    if 'mf297d.stock_bootstrap=1' in args:
        return {'state':'stock-bootstrap-ram','luci_sysupgrade_ready':False,'message':'Stoktan RAM gecisi tamam. Sonraki adim: prepare, recovery, verify-reset, nand.'}
    return {'state':'other-or-maintenance','luci_sysupgrade_ready':False,'message':'Normal NAND sistemi dogrulanmadi. Bir kurulum suruyorsa ikinci yazici baslatmayin.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=['status', 'prepare', 'recovery', 'verify-reset', 'nand'])
    parser.add_argument('--ready', type=Path, default=Path.home() / 'MF297D-ilk-kurulum')
    parser.add_argument('--router', default='192.168.1.1')
    parser.add_argument('--backup', action='store_true', help='Also save the complete stock backup')
    args = parser.parse_args()
    if args.step=='status':
        from prepare_install import Device
        device=Device(args.router)
        try: print(json.dumps(installation_status(device),indent=2,ensure_ascii=False))
        finally: device.close()
        return
    stock = Path(__file__).resolve().parent
    kit = stock.parent
    if args.step == 'prepare':
        checks = kit / 'INSTALL-SHA256SUMS'
        if not checks.is_file():
            parser.error('Use the extracted MF297D-Ilk-Kurulum.zip package.')
        for line in checks.read_text(encoding='utf-8').splitlines():
            digest, name = line.split('  ', 1)
            path = (kit / name).resolve()
            if not path.is_relative_to(kit.resolve()):
                parser.error('Invalid checksum path')
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                parser.error('Package checksum mismatch: ' + name)
        command = [sys.executable, str(stock / 'prepare_install.py'),
                   '--nand', str(kit / 'firmware/openwrt-mf297d-6.18.60-nss-nand.bin'),
                   '--ram', str(kit / 'firmware/openwrt-mf297d-6.18.60-nss-initramfs.itb'),
                   '--profile', str(kit / 'firmware/RAM-PROFILE.json'),
                   '--kexec', str(kit / 'tools/kexec-aarch64'),
                   '--router', args.router, '--out', str(args.ready)]
        if args.backup:
            command.append('--backup')
    else:
        flag = {'recovery': '--phase-a', 'verify-reset': '--verify-reset', 'nand': '--phase-b'}[args.step]
        command = [sys.executable, str(stock / 'install.py'), '--ready', str(args.ready), flag]
    subprocess.run(command, check=True)


if __name__ == '__main__':
    main()
