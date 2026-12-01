#!/bin/sh
set -eu

# Apply these rules in the browser container's own network namespace. The app
# talks over a Unix socket and the browser requires no incoming IP connections.
iptables -w -P OUTPUT DROP
iptables -w -P INPUT DROP
iptables -w -P FORWARD DROP
iptables -w -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -w -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT

# Docker's internal resolver is DNATed to a local ephemeral port.
iptables -w -A OUTPUT -d 127.0.0.11 -p udp -j ACCEPT
iptables -w -A OUTPUT -d 127.0.0.11 -p tcp -j ACCEPT
iptables -w -A INPUT -i lo -d 127.0.0.11 -p udp -j ACCEPT
iptables -w -A INPUT -i lo -d 127.0.0.11 -p tcp -j ACCEPT
if [ -n "${DRA_PROXY_BROWSER_UPSTREAM:-}" ]; then
    proxy_dir=/opt/dra/transport
    upstream=$(/install/.venv/bin/python "$proxy_dir/browser_proxy.py" --address-of "$DRA_PROXY_BROWSER_UPSTREAM")
    read -r upstream_ip upstream_port <<EOF
$upstream
EOF
    # Only the root relay may connect to the existing proxy endpoint.
    iptables -w -A OUTPUT -p tcp -d "$upstream_ip" --dport "$upstream_port" -m owner --uid-owner 0 -j ACCEPT
    iptables -w -A OUTPUT -o lo -p tcp -d 127.0.0.1 --dport 18776 -j ACCEPT
    iptables -w -A INPUT -i lo -p tcp -d 127.0.0.1 --dport 18776 -j ACCEPT
    /install/.venv/bin/python "$proxy_dir/browser_proxy.py" --upstream-ip "$upstream_ip" \
        --upstream-port "$upstream_port" --hosts "$DRA_PROXY_BROWSER_TARGETS" &
    relay_pid=$!
    /install/.venv/bin/python - "$relay_pid" <<'PY'
import os
import socket
import sys
import time

for _ in range(30):
    os.kill(int(sys.argv[1]), 0)
    try:
        with socket.create_connection(("127.0.0.1", 18776), timeout=0.3):
            break
    except OSError:
        time.sleep(0.1)
else:
    raise SystemExit("Isolated browser proxy failed to start")
PY
    export DRA_PUBLIC_BROWSER_PROXY=http://127.0.0.1:18776
    unset DRA_PROXY_BROWSER_UPSTREAM DRA_PROXY_BROWSER_TARGETS
else
    for range in 0.0.0.0/8 10.0.0.0/8 100.64.0.0/10 127.0.0.0/8 169.254.0.0/16 172.16.0.0/12 192.0.0.0/24 192.0.2.0/24 192.88.99.0/24 192.168.0.0/16 198.18.0.0/15 198.51.100.0/24 203.0.113.0/24 224.0.0.0/3; do
        iptables -w -A OUTPUT -d "$range" -j REJECT
    done
    iptables -w -A OUTPUT -p tcp -m multiport --dports 80,443 -j ACCEPT
fi
test "$(cat /proc/sys/net/ipv6/conf/all/disable_ipv6)" = 1

install -d -m 0770 -o ldruser -g ldruser /run/dra-browser
# /data is a tmpfs: a restart remounts it owned by root, and the profile dir
# has to exist before the unprivileged browser can write into it.
install -d -m 0700 -o ldruser -g ldruser /data/chromium-profile
export HOME=/home/ldruser
exec setpriv --reuid=ldruser --regid=ldruser --init-groups \
    --inh-caps=-all --ambient-caps=-all --bounding-set=-all --no-new-privs \
    /usr/local/bin/dra-start-x11 /install/.venv/bin/python -m research_verify.public_browser
