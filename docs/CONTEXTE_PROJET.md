# Contexte du projet — Contrôleur d'Accès Réseau (NAC) Zero-Trust

## 0. Consignes pour une nouvelle discussion
- Lis ce document avant de répondre. La structure du code est dans `FILE_MAP.md`.
- Travaille sur la phase en cours (section 10), une étape testable à la fois.
- Pour chaque code, indique le fichier, la machine où l'exécuter et la commande de test.
- Signale tout changement d'architecture avant de l'appliquer.
- Explique chaque travail : ce qu’on fait, pourquoi, et comment vérifier.

## 1. Objectif
1. **Surveiller** en temps réel les flux traversant une passerelle Linux Debian.
2. **Détecter** les comportements anormaux : règles déterministes + *Isolation Forest*.
3. **Isoler** uniquement l'équipement suspect avec `nftables`.
4. **Piloter** depuis un tableau de bord web : alertes, historique, levée de quarantaine.

## 2. Topologie (Oracle VirtualBox)

```text
Client_test ── reseau_client ── Passerelle_Debian ── reseau_serveur ── Serveur_test
192.168.10.2        .10.1 (enp0s3)    (enp0s8) .20.1                   192.168.20.2
```

| VM | Interface | Adresse | Passerelle |
|---|---|---|---|
| Client_test | enp0s3 | 192.168.10.2/24 | 192.168.10.1 |
| Passerelle_Debian | enp0s3 | 192.168.10.1/24 | — |
| Passerelle_Debian | enp0s8 | 192.168.20.1/24 | — |
| Passerelle_Debian | enp0s9 (optionnel) | Host-Only ou NAT (administration) | — |
| Serveur_test | enp0s3 | 192.168.20.2/24 | 192.168.20.1 |

Sur la passerelle : `net.ipv4.ip_forward = 1`.

## 3. Fonctionnement

| Étape | Ce qui se passe |
|---|---|
| **Identifier** | Nouvelle IP/MAC sur 192.168.10.0/24, rôle (Admin, Employé, Invité, IoT), droits stricts par défaut |
| **Observer** | La sonde mesure les flux (débit, ports contactés, fréquence) sans les bloquer |
| **Isoler** | Si le score dépasse le seuil, l'IP est ajoutée à la quarantaine `nftables` |
| **Piloter** | L'administrateur voit l'alerte, vérifie, puis réintègre en un clic |

```text
paquets → sonde → indicateurs → API → règles + IA → décision → nftables
                                 │
                                 └→ base de données → tableau de bord
```

## 4. Choix techniques (proposés, à valider)
- API **FastAPI** sur la passerelle : elle peut appeler `nft` directement.
- Base **SQLite** locale pour commencer. MariaDB sur Laragon reste possible via `enp0s9`.
- Capture avec **Scapy**, IA avec **scikit-learn**.
- Dashboard en HTML/CSS/JavaScript, servi par l'API.

## 5. Base de données

| Table | Champs principaux |
|---|---|
| `devices` | id, ip, mac, role, status, first_seen, last_seen |
| `alerts` | id, device_id, source (règle ou IA), reason, risk_score, created_at |
| `quarantine_history` | id, device_id, started_at, ended_at, reason, released_by |
| `metrics` | id, device_id, window_start, packets, bytes, distinct_ports, distinct_dests |

## 6. API prévue

| Méthode | Route | Rôle |
|---|---|---|
| POST | `/api/telemetry` | Recevoir les indicateurs de la sonde |
| GET | `/api/devices` | Lister les appareils et leur statut |
| GET | `/api/alerts` | Lire les alertes |
| POST | `/api/devices/{id}/quarantine` | Isoler |
| POST | `/api/devices/{id}/release` | Réintégrer |

Toutes les routes sont protégées (jeton au minimum).

## 7. Base nftables

```nft
table ip zerotrust
delete table ip zerotrust

table ip zerotrust {
    set quarantaine {
        type ipv4_addr
    }
    chain forward {
        type filter hook forward priority filter; policy accept;
        ip saddr @quarantaine counter drop
    }
    chain input {
        type filter hook input priority filter; policy accept;
        iifname "enp0s3" ip saddr @quarantaine counter drop
    }
}
```

```bash
sudo nft -f network/nftables/zerotrust.nft
sudo nft add element ip zerotrust quarantaine '{ 192.168.10.2 }'     # isoler
sudo nft delete element ip zerotrust quarantaine '{ 192.168.10.2 }'  # réintégrer
```

`policy accept` sert à démarrer le lab. Les droits stricts par rôle viendront ensuite.

## 8. Points de vigilance
- **Même sous-réseau :** le trafic entre deux clients de 192.168.10.0/24 ne passe pas par la passerelle. `nftables` ne peut donc pas le bloquer ici (il faudrait par exemple l'isolation de ports sur un switch).
- **Accès à la passerelle :** bloquer seulement `forward` laisse le suspect atteindre SSH et l'API, d'où la chaîne `input`.
- **Changement d'IP :** un appareil peut contourner le blocage. Ajouter ensuite un set sur l'adresse MAC (elle aussi falsifiable).
- **Connexions établies :** le `drop` doit rester avant toute règle `established,related accept`.
- **Redémarrage :** le set est vidé. L'API doit réappliquer les quarantaines depuis la base.
- **Entraînement IA :** collecter d'abord du trafic normal. Sans cela, le score n'a pas de sens.
- **Faux positifs :** ne jamais isoler la passerelle ni le poste d'administration.
- **Sécurité :** valider chaque IP avant d'appeler `nft`, sans construire de commande shell par concaténation.

## 9. Scénarios de validation
1. Le client joint le serveur (`ping 192.168.20.2`).
2. Un scan `nmap` du client vers le serveur génère une alerte puis une quarantaine.
3. Un second client (`192.168.10.3`, VM à ajouter) garde son accès pendant ce temps.
4. La réintégration depuis le dashboard rétablit l'accès.

## 10. Avancement
- [ ] 1. Réseau du lab  ← **phase en cours**
- [ ] 2. Quarantaine manuelle
- [ ] 3. Sonde
- [ ] 4. API et base
- [ ] 5. Règles déterministes
- [ ] 6. Isolation Forest
- [ ] 7. Dashboard
- [ ] 8. Tests et documentation

## 11. Journal de travail
À compléter à la fin de chaque séance.

| Date | Fait | Problèmes | Prochaine étape |
|---|---|---|---|
| 14/12/2026 | Organisation du projet | — | Configurer les 3 VM |
| 14/12/2026 | Scripts et guide de la phase 1 | — | Exécuter et tester le lab |
