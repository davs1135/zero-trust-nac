"""Seul module autorisé à appeler nft."""
import ipaddress
import subprocess

RESEAU_CLIENTS = ipaddress.ip_network("192.168.10.0/24")
PROTEGEES = {ipaddress.ip_address("192.168.10.1")}   # jamais isolées


def isoler(ip):
    """Ajoute l'IP à la quarantaine. Renvoie True en cas de succès."""
    try:
        adresse = ipaddress.ip_address(ip)
    except ValueError:
        return False
    if adresse not in RESEAU_CLIENTS or adresse in PROTEGEES:
        return False
    # Liste d'arguments, sans shell : rien ne peut être injecté
    resultat = subprocess.run(
        ["nft", "add", "element", "ip", "zerotrust", "quarantaine",
         "{ %s }" % adresse],
        capture_output=True, text=True)
    if resultat.returncode != 0:
        print("Erreur nft :", resultat.stderr.strip())
    return resultat.returncode == 0
