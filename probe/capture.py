#!/usr/bin/env python3
"""Sonde : mesure le trafic des clients et isole les comportements suspects."""
import sys
import time
from collections import defaultdict
from pathlib import Path

# Permet d'importer les dossiers ai/ et api/ situés à la racine du projet
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scapy.all import IP, TCP, UDP, sniff

from ai.rules import evaluer
from api import database
from api.services.firewall import isoler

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
    print(f"Sonde active sur {INTERFACE} (Ctrl+C pour arrêter)", flush=True)
    try:
        while True:
            paquets = sniff(iface=INTERFACE, filter=FILTRE, timeout=FENETRE, chainCC=True)
            for ip, f in mesurer(paquets).items():
                print(f"{time.strftime('%H:%M:%S')}  {ip:15}  "
                      f"paquets={f['paquets']:<5} octets={f['octets']:<7} "
                      f"ports={len(f['ports']):<5} destinations={len(f['destinations'])}")
                raison = evaluer(f)
                if raison and isoler(ip):
                    database.ouvrir(ip, raison)
                    print(f"  !!! ALERTE : {raison} -> {ip} en quarantaine")
    except KeyboardInterrupt:
        print("\nArrêt de la sonde.")


if __name__ == "__main__":
    main()
