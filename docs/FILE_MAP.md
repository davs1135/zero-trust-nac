# File map — NAC Zero-Trust

Structure proposée : un dossier par couche, un seul dépôt Git.

```text
zero-trust-nac/
├── README.md                  # Présentation courte et démarrage rapide
├── .gitignore                 # .env, *.db, *.joblib, __pycache__, .venv
├── .env.example               # Variables sans secrets (interfaces, seuil, jeton)
├── requirements.txt           # Dépendances Python
│
├── docs/
│   ├── CONTEXTE_PROJET.md     # Document à donner à chaque nouvelle discussion
│   ├── FILE_MAP.md            # Ce fichier
│   ├── phase1_reseau.md       # Guide expliqué de la phase 1
│   └── tests.md               # Scénarios de test et résultats
│
├── network/                   # Couche 1 : plan réseau
│   ├── nftables/
│   │   └── zerotrust.nft      # Table, sets de quarantaine, chaînes
│   └── setup/
│       ├── gateway.sh         # IP, ip_forward, chargement de nftables
│       ├── client.sh          # IP et passerelle du client
│       └── server.sh          # IP et passerelle du serveur
│
├── probe/                     # Couche 1 : télémétrie
│   ├── capture.py             # Capture des métadonnées sur enp0s3
│   ├── features.py            # Indicateurs par IP et par fenêtre de temps
│   └── sender.py              # Envoi des indicateurs à l'API
│
├── ai/                        # Détection
│   ├── rules.py               # Règles déterministes (scan, rafales, volume)
│   ├── train.py               # Entraînement d'Isolation Forest (trafic normal)
│   ├── score.py               # Calcul du score de risque (0 à 100)
│   ├── data/                  # Jeux de données collectés (non versionnés)
│   └── models/                # Modèles .joblib (non versionnés)
│
├── api/                       # Couche 2 : cœur applicatif
│   ├── main.py                # Point d'entrée FastAPI
│   ├── config.py              # Lecture du .env
│   ├── database.py            # Connexion SQLite / MariaDB
│   ├── models.py              # Tables
│   ├── schemas.py             # Format des requêtes et réponses
│   ├── routes/
│   │   ├── devices.py         # Inventaire, quarantaine, réintégration
│   │   ├── telemetry.py       # Réception des données de la sonde
│   │   └── alerts.py          # Alertes et historique
│   └── services/
│       ├── decision.py        # AUTORISÉ / SURVEILLÉ / QUARANTAINE
│       └── firewall.py        # Seul module autorisé à appeler nft
│
├── dashboard/                 # Couche 3 : interface web
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
│
├── systemd/
│   ├── zt-api.service
│   └── zt-probe.service
│
└── tests/
    ├── test_rules.py
    ├── test_decision.py
    └── attacks/
        ├── port_scan.sh       # nmap, dans le lab uniquement
        └── burst.sh           # Rafale de requêtes, dans le lab uniquement
```

## Ordre de création

| Phase | Dossiers | Terminé quand |
|---|---|---|
| 1. Réseau | `network/setup` | Le client joint le serveur via la passerelle |
| 2. Quarantaine manuelle | `network/nftables` | Une IP est bloquée puis débloquée à la main |
| 3. Sonde | `probe` | Les indicateurs par IP s'affichent en direct |
| 4. API et base | `api` | La quarantaine fonctionne via une requête HTTP |
| 5. Règles | `ai/rules.py` | Un scan de ports déclenche la quarantaine |
| 6. IA | `ai` | Le modèle entraîné produit un score |
| 7. Dashboard | `dashboard` | Alertes visibles, réintégration en un clic |
| 8. Finalisation | `tests`, `systemd`, `docs` | La démonstration complète est reproductible |
