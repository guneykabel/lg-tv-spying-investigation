#!/bin/sh
# targeted root diagnostics -> /tmp/rootdiag2.txt

out=/tmp/rootdiag2.txt
: >"$out"
chmod 644 "$out"

p() { echo "" >>"$out"; echo "##### $* #####" >>"$out"; }
r() { echo "\$ $*" >>"$out"; "$@" >>"$out" 2>&1; echo "(rc=$?)" >>"$out"; }

p "identity"
r id

p "hb-service-unit"
echo "--- /var/luna-service2-dev/services.d/org.webosbrew.hbchannel.service.service ---" >>"$out"
cat /var/luna-service2-dev/services.d/org.webosbrew.hbchannel.service.service >>"$out" 2>&1
echo "" >>"$out"
r ls -la /var/luna-service2-dev/services.d
r ls -la /var/luna-service2-dev

p "hb-manifest"
cat /var/luna-service2-dev/manifests.d/org.webosbrew.hbchannel.json >>"$out" 2>&1
echo "" >>"$out"
cat /var/luna-service2-dev/client-permissions.d/org.webosbrew.hbchannel.service.root.json >>"$out" 2>&1
echo "" >>"$out"
cat /var/luna-service2-dev/api-permissions.d/org.webosbrew.hbchannel.service.api.public.json >>"$out" 2>&1

p "webosbrew-dir"
r ls -la /var/lib/webosbrew
echo "--- startup.sh head ---" >>"$out"
head -n 60 /var/lib/webosbrew/startup.sh >>"$out" 2>&1

p "devmode-systemd"
echo "--- /etc/systemd/system/devmode.service ---" >>"$out"
cat /etc/systemd/system/devmode.service >>"$out" 2>&1
echo "" >>"$out"
echo "--- /etc/systemd/system/scripts/devmode.sh ---" >>"$out"
cat /etc/systemd/system/scripts/devmode.sh >>"$out" 2>&1

p "running-services"
for c in /proc/[0-9]*/cmdline; do
    tr '\0' ' ' <"$c" 2>/dev/null
    echo ""
done | sed -e 's/ *$//' | grep -E "hbchannel|ls-hubd|node .*service" | sort -u >>"$out" 2>&1

p "devmode-enabled"
r ls -la /var/luna/preferences/devmode_enabled

p "what-created-luna-dirs"
r ls -la /var/luna-service2/services.d /var/luna-service2/manifests.d

p "end"
echo DONE >>"$out"
