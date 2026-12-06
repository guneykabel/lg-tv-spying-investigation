#!/bin/sh
# read-only diagnostics; writes to /tmp/rootdiag.txt

out=/tmp/rootdiag.txt
: >"$out"
chmod 644 "$out"

sec() { echo "" >>"$out"; echo "########## $* ##########" >>"$out"; }
run() { echo "\$ $*" >>"$out"; "$@" >>"$out" 2>&1; echo "(rc=$?)" >>"$out"; }

sec id
run id
run uname -a

sec mounts
grep -E " / | /usr | /var|/media|/etc" /proc/mounts >>"$out" 2>&1

sec writable-checks
for d in / /usr /usr/share/luna-service2 /usr/share/luna-service2/services.d /var /var/luna-service2 /var/run/ls2 /var/palm/ls2-dev /etc/systemd/system /lib/systemd/system /media/developer; do
    if [ -e "$d" ]; then
        if touch "$d/.wtest.$$" 2>/dev/null; then echo "WRITABLE $d" >>"$out"; rm -f "$d/.wtest.$$"; else echo "readonly $d" >>"$out"; fi
    else
        echo "missing  $d" >>"$out"
    fi
done

sec var-luna-service2
run ls -la /var/luna-service2
run ls -la /var/run/ls2
run ls -la /var/palm/ls2-dev
run ls -la /var/palm/ls2-dev/services/pub

sec devmode-scripts
run ls -la /lib/systemd/system/scripts
run ls -la /etc/init
run find /lib/systemd /etc/systemd /usr/lib/systemd -iname "*devmode*"
run find / -maxdepth 3 -iname "*devmode*" -not -path "/proc/*" -not -path "/sys/*"

sec systemd-units-var
run ls -la /etc/systemd/system
run ls -la /lib/systemd/system/scripts/devmode.sh

sec devmode-script-content
echo "--- /lib/systemd/system/scripts/devmode.sh ---" >>"$out"
head -n 120 /lib/systemd/system/scripts/devmode.sh >>"$out" 2>&1

sec dev-app-service-registration
run find /var /tmp -maxdepth 4 -name "*hbchannel*" -not -path "/tmp/slopbro*"
run grep -rl "hbchannel" /var /tmp 2>/dev/null

sec systemctl
run systemctl list-units --all --no-pager
run systemctl list-unit-files --no-pager

sec ls-hubd
run ps aux
run ls -la /usr/share/luna-service2/services.d | head -n 5
run cat /usr/share/luna-service2/services.d/com.palm.service.devmode.service

sec media-developer
run ls -la /media/developer
run ls -la /var/luna/preferences/devmode_enabled

sec startup-hooks-present
run ls -la /var/lib/webosbrew
run ls -la /media/cryptofs/apps/usr/palm/services/com.palmdts.devmode.service

sec luna-tools
run ls -la /usr/bin/ls-control /usr/bin/ls-monitor /usr/bin/luna-send /usr/sbin/ls-control

sec done
echo "END" >>"$out"
