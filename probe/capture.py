#!/usr/bin/env python3
"""Sonde : mesure le trafic des clients, sans rien bloquer."""
import time
from collections import defaultdict

from scapy.all import IP, TCP, UDP, sniff

INTERFACE = "enp0s3"                 # côté clients
FILTRE = "ip and src net 192.168.10.0/24 and not src host 192.168.10.1"
FENETRE = 5                          # durée d'une mesure, en secondes


def nouvelle_fiche():
    return {"paquets": 0, "octets": 0, "ports": set(), "destinations": set()}


def mesurer(paquets):
    """Résume une liste de paquets : une fiche par IP source."""
    fiches = defaultdict(nouvelle_fiche)
    for p in paquets:
        if IP not in p:
            continue
        fiche = fiches[p[IP].src]
        fiche["paquets"] += 1
        fiche["octets"] += len(p)
        fiche["destinations"].add(p[IP].dst)
        for protocole in (TCP, UDP):
            if protocole in p:
                fiche["ports"].add(p[protocole].dport)
    return fiches


def main():
    print(f"Sonde active sur {INTERFACE} (Ctrl+C pour arrêter)")
    try:
        while True:
            paquets = sniff(iface=INTERFACE, filter=FILTRE, timeout=FENETRE)
            for ip, f in mesurer(paquets).items():
                print(f"{time.strftime('%H:%M:%S')}  {ip:15}  "
                      f"paquets={f['paquets']:<5} octets={f['octets']:<7} "
                      f"ports={len(f['ports']):<5} destinations={len(f['destinations'])}")
    except KeyboardInterrupt:
        print("\nArrêt de la sonde.")


if __name__ == "__main__":
    main()
