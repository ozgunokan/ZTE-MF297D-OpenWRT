#!/bin/sh
set -eu
root=$(mktemp -d)
SESSION_SCRIPT=${SESSION_SCRIPT:-/usr/sbin/mf297d-qmi-session}
mkdir -p "$root/bin"
trap 'rm -rf "$root"' EXIT
cat > "$root/bin/sleep" <<'SH'
#!/bin/sh
n=$(cat "$TEST_ROOT/lap" 2>/dev/null || echo 0)
n=$((n + 1)); echo "$n" > "$TEST_ROOT/lap"
[ "$n" -le 4 ]
SH
cat > "$root/bin/ubus" <<'SH'
#!/bin/sh
n=$(cat "$TEST_ROOT/lap")
up=true; cid=18
[ "$TEST_MODE" != owner-changed ] || cid=19
[ "$TEST_MODE" != manually-down ] || up=false
printf '{"up":%s,"l3_device":"qmimux0","data":{"cid_4":"%s","pdh_4":"123","cid_6":"20","pdh_6":"456"},"ipv4-address":[{"address":"100.64.0.2"}]}' "$up" "$cid"
SH
cat > "$root/bin/uqmi" <<'SH'
#!/bin/sh
n=$(cat "$TEST_ROOT/lap")
case "$*" in
 *--get-current-settings*)
 ip=100.64.0.2
 [ "$TEST_MODE" != address-change ] || ip=100.64.0.3
 printf '{"ipv4":{"ip":"%s"}}\n' "$ip"; exit 0;;
esac
case "$TEST_MODE" in
 disconnected|owner-changed|manually-down) echo '"disconnected"';;
 transient) if [ "$n" = 1 ]; then echo '"disconnected"'; else echo '"connected"'; fi;;
 timeout) exit 1;;
 interrupted) if [ "$n" = 1 ] || [ "$n" = 3 ]; then echo '"disconnected"'; else exit 1; fi;;
 ipv6-lost) case "$*" in *wds,20*) echo '"disconnected"';; *) echo '"connected"';; esac;;
 *) echo '"connected"';;
esac
SH
cat > "$root/bin/logger" <<'SH'
#!/bin/sh
printf '%s\n' "$*" >> "$TEST_ROOT/log"
SH
chmod 755 "$root"/bin/*
export TEST_ROOT="$root"
export PATH="$root/bin:$PATH"
for mode in healthy disconnected transient timeout interrupted address-change owner-changed manually-down ipv6-lost; do
 export TEST_MODE="$mode"
 echo 0 > "$root/lap"
 : > "$root/log"
 rc=0
 sh "$SESSION_SCRIPT" lte /dev/mock qmimux0 18 123 20 456 1 || rc=$?
 case "$mode" in disconnected|address-change|ipv6-lost) expected=1;; *) expected=0;; esac
 [ "$rc" = "$expected" ] || { echo "FAIL $mode rc=$rc"; exit 1; }
 if [ "$expected" = 1 ]; then test -s "$root/log"; else test ! -s "$root/log"; fi
 echo "PASS $mode"
done
