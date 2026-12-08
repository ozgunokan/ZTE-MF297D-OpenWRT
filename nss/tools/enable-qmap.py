#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Apply the MF297D QMAP data-path patch to uqmi and any image override.

Preflight all inputs before writing. Unsupported source revisions fail closed;
re-running this tool on the same revision is safe. No router commands are run.
"""
import argparse
from pathlib import Path
import re
import shutil

INTEGRATION = Path(__file__).resolve().parents[1]


def patch_hunks(patch):
    hunks = []
    for line in patch.splitlines(keepends=True):
        if line.startswith('@@ '):
            hunks.append([[], []])
        elif hunks and line[:1] in (' ', '+', '-'):
            if line[0] != '+':
                hunks[-1][0].append(line[1:])
            if line[0] != '-':
                hunks[-1][1].append(line[1:])
    if not hunks:
        raise ValueError('Empty QMAP patch')
    return [(''.join(old), ''.join(new)) for old, new in hunks]


def transform(text):
    hunks = patch_hunks((INTEGRATION/'patches/uqmi-qmap.patch').read_text(encoding='utf-8'))
    # A partially applied or different QMAP patch must never be silently accepted.
    if all(text.count(new) == 1 for _, new in hunks):
        return session_transform(text)
    if 'proto_config_add_boolean qmap' in text:
        raise ValueError('Different/partial QMAP implementation; restore the uqmi source first')
    for old, new in hunks:
        if text.count(old) != 1:
            raise ValueError('Unsupported uqmi source: QMAP patch context does not match uniquely')
        text = text.replace(old, new, 1)
    return session_transform(text)


def session_transform(text):
    """Attach a netifd-owned task only to MF297D QMAP calls."""
    anchor = '\n}\n\nqmi_wds_stop() {'
    hook = '''
	# MF297D QMAP: keep netifd informed of the actual WDS call and IPv4 address.
	if [ -n "$muxif" ] && [ "$(cat /tmp/sysinfo/board_name 2>/dev/null)" = 'zte,mf297d' ]; then
		local static4=0
		[ "$dhcp" = 1 ] || static4=1
		proto_run_command "$interface" /usr/sbin/mf297d-qmi-session \\
			"$interface" "$device" "$ifname" "$cid_4" "$pdh_4" "$cid_6" "$pdh_6" "$static4"
	fi
'''
    teardown = '\techo "Stopping network $interface"'
    kill = '\t# Stop the session task before intentionally stopping WDS.\n\tproto_kill_command "$interface"\n\n'
    if 'proto_run_command "$interface" /usr/sbin/mf297d-qmi-session' in text:
        if text.count(hook + anchor) != 1 or text.count(kill + teardown) != 1:
            raise ValueError('Partial/different MF297D QMI session integration')
        return text
    if text.count(anchor) != 1 or text.count(teardown) != 1:
        raise ValueError('Unsupported QMI session integration context')
    return text.replace(anchor, hook + anchor, 1).replace(teardown, kill + teardown, 1)


def network_defaults(text):
    """Only fill absent options in the existing named LTE QMI section."""
    sections = re.split(r'(?=^config\s)', text, flags=re.M)
    for index, section in enumerate(sections):
        if not re.match(r"config\s+interface\s+['\"]?lte['\"]?\s*(?:\n|$)", section):
            continue
        if not re.search(r"^\s*option\s+proto\s+['\"]?qmi['\"]?\s*$", section, re.M):
            continue
        for key, value in [('qmap', '1'), ('mux_id', '1'), ('dl_max_size', '16384'), ('dl_max_count', '32')]:
            if not re.search(r'^\s*option\s+' + key + r'\s', section, re.M):
                section = section.rstrip() + f"\n\toption {key} '{value}'\n"
        # IPv4 defaults to modem-native reconnect. Preserve an owner's explicit
        # choice and do not change IPv6/dual-stack connection semantics.
        if re.search(r"^\s*option\s+pdptype\s+['\"]?ip['\"]?\s*$", section, re.M):
            if not re.search(r'^\s*option\s+autoconnect\s', section, re.M):
                section = section.rstrip() + "\n\toption autoconnect '1'\n"
        sections[index] = section
    return ''.join(sections)


def enable(tree):
    package = tree/'package/network/utils/uqmi/files/lib/netifd/proto/qmi.sh'
    override = tree/'files/lib/netifd/proto/qmi.sh'
    if not package.is_file():
        raise ValueError('uqmi protocol source missing: ' + str(package))
    updates = []
    for path in (package, override):
        if path.is_file():
            try:
                updates.append((path, transform(path.read_text(encoding='utf-8'))))
            except ValueError as error:
                raise ValueError(str(path) + ': ' + str(error)) from error
    network = tree/'files/etc/config/network'
    if network.is_file():
        updates.append((network, network_defaults(network.read_text(encoding='utf-8'))))
    # All source checks succeeded; write only now. Never touch watchdog files.
    for path, content in updates:
        path.write_text(content, encoding='utf-8', newline='\n')
    for name in ('etc/uci-defaults/97-mf297d-qmap', 'usr/sbin/mf297d-qmi-session'):
        dest = tree/'files'/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(INTEGRATION/'overlay/files'/name, dest)
        dest.chmod(0o755)
    print('MF297D QMAP: uqmi data aggregation integrated; watchdog unchanged')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tree', type=Path)
    args = parser.parse_args()
    enable(args.tree.resolve())
