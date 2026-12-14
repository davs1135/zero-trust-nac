#!/usr/bin/env bash
# Passerelle_Debian : deux réseaux internes + un accès NAT, et routage activé.
set -euo pipefail                      # arrêt dès la première erreur
[ "$(id -u)" -eq 0 ] || { echo "Lance ce script en root"; exit 1; }

# Sauvegarde de la configuration d'origine (une seule fois)
[ -f /etc/network/interfaces.bak ] || cp /etc/network/interfaces /etc/network/interfaces.bak

cat > /etc/network/interfaces <<'CONF'
auto lo
iface lo inet loopback

# Côté clients (reseau_client)
auto enp0s3
iface enp0s3 inet static
    address 192.168.10.1/24

# Côté serveurs (reseau_serveur)
auto enp0s8
iface enp0s8 inet static
    address 192.168.20.1/24

# NAT VirtualBox : Internet pour la passerelle
auto enp0s9
iface enp0s9 inet dhcp
CONF

# Autorise le noyau à transmettre les paquets d'une interface à l'autre
echo "net.ipv4.ip_forward = 1" > /etc/sysctl.d/99-zerotrust.conf
sysctl -p /etc/sysctl.d/99-zerotrust.conf

echo "Terminé. Redémarre avec : reboot"
