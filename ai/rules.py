"""Règles déterministes : des seuils simples sur une fenêtre de 5 secondes."""

SEUIL_PORTS = 100        # ports différents contactés : scan de ports
SEUIL_PAQUETS = 2000     # paquets envoyés : rafale


def evaluer(fiche):
    """Renvoie la raison de l'alerte, ou None si le trafic semble normal."""
    if len(fiche["ports"]) >= SEUIL_PORTS:
        return f"scan de ports ({len(fiche['ports'])} ports)"
    if fiche["paquets"] >= SEUIL_PAQUETS:
        return f"rafale ({fiche['paquets']} paquets)"
    return None
