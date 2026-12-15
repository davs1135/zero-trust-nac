"""Historique des quarantaines dans une base SQLite (un simple fichier)."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent / "zerotrust.db"


def requete(sql, valeurs=()):
    """Exécute une requête, enregistre et renvoie les lignes."""
    with closing(sqlite3.connect(BASE)) as connexion, connexion:
        connexion.row_factory = sqlite3.Row
        connexion.execute("""CREATE TABLE IF NOT EXISTS quarantaines (
            id INTEGER PRIMARY KEY,
            ip TEXT NOT NULL,
            raison TEXT NOT NULL,
            debut TEXT NOT NULL,
            fin TEXT)""")
        return [dict(ligne) for ligne in connexion.execute(sql, valeurs)]


def maintenant():
    return datetime.now().isoformat(timespec="seconds")


def ouvrir(ip, raison):
    """Note le début d'une quarantaine, sans doublon."""
    if not requete("SELECT 1 FROM quarantaines WHERE ip = ? AND fin IS NULL", (ip,)):
        requete("INSERT INTO quarantaines (ip, raison, debut) VALUES (?, ?, ?)",
                (ip, raison, maintenant()))


def fermer(ip):
    requete("UPDATE quarantaines SET fin = ? WHERE ip = ? AND fin IS NULL",
            (maintenant(), ip))


def historique():
    return requete("SELECT * FROM quarantaines ORDER BY id DESC")


def actives():
    return requete("SELECT * FROM quarantaines WHERE fin IS NULL")
