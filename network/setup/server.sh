#!/usr/bin/env bash
# Serveur_test
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Lance ce script en root"; exit 1; }

[ -f /etc/network/interfaces.bak ] || cp /etc/network/interfaces /etc/network/interfaces.bak

cat > /etc/network/interfaces <<'CONF'
auto lo
iface lo inet loopback

auto enp0s3
iface enp0s3 inet static
    address 192.168.20.2/24
    gateway 192.168.20.1
CONF

echo "Terminé. Éteins la VM (poweroff) puis passe la carte sur reseau_serveur."
