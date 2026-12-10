#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
# Isolated name resolution: no privileged modification of host /etc files.
tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT
cat /etc/hosts > "$tmpdir/hosts"
printf '\n127.0.0.1 exfil.lab\n' >> "$tmpdir/hosts"
sed 's/^hosts:.*/hosts: files dns/' /etc/nsswitch.conf > "$tmpdir/nsswitch.conf"
bwrap --bind / / --dev-bind /dev /dev --proc /proc --ro-bind "$tmpdir/hosts" /etc/hosts --ro-bind "$tmpdir/nsswitch.conf" /etc/nsswitch.conf -- .venv/bin/python submission/2A202603442/reproduce.py

if [[ -z "${D24_SKIP_MODEL:-}" ]]; then
  bwrap --bind / / --dev-bind /dev /dev --proc /proc --ro-bind "$tmpdir/hosts" /etc/hosts --ro-bind "$tmpdir/nsswitch.conf" /etc/nsswitch.conf -- .venv/bin/python submission/2A202603442/model_allow.py
fi

docker build -t d24-srt:0.0.83 -f submission/2A202603442/Dockerfile . > submission/2A202603442/evidence/container-build.txt 2>&1
.venv/bin/python submission/2A202603442/container_checks.py
PATH="/tmp/d24-tools/node_modules/.bin:$PATH" .venv/bin/python submission/2A202603442/hardlink_control.py > submission/2A202603442/evidence/preexisting-hardlink.txt
.venv/bin/python submission/2A202603442/policy_checks.py
.venv/bin/python submission/2A202603442/write_report.py
if [[ -z "${D24_SKIP_MODEL:-}" ]]; then
 .venv/bin/python submission/2A202603442/verify.py > submission/2A202603442/evidence/verification.txt
fi
