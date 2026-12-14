# Phase 1 — Le réseau du lab

**But :** `Client_test` joint `Serveur_test` en passant obligatoirement par `Passerelle_Debian`.

## Les notions à comprendre
- **Adresse IP et /24 :** dans `192.168.10.2/24`, les trois premiers nombres désignent le réseau, le dernier la machine.
- **Réseau interne VirtualBox :** un câble virtuel. Seules les VM qui portent le même nom de réseau se voient.
- **Passerelle :** la machine à qui l'on envoie les paquets destinés à un autre réseau.
- **ip_forward :** par défaut, Linux ignore les paquets qui ne lui sont pas destinés. Activé, il les fait suivre.
- **NAT :** la carte qui donne Internet à une VM à travers ton PC.

## Étape 1 — Créer les 3 VM
Installe Debian sans interface graphique (cochez « serveur SSH » et « utilitaires usuels »). Tu peux installer une VM puis la cloner, en choisissant « générer de nouvelles adresses MAC ».

**Pourquoi :** sans bureau, les VM sont légères. Des MAC identiques provoqueraient des conflits.

Pendant l'installation et l'étape 3, chaque VM garde une seule carte en **NAT**.

## Étape 2 — Mettre le projet sur GitHub
Crée un dépôt `zero-trust-nac` et envoie-y ce dossier depuis ton PC.

**Pourquoi :** les VM le récupèrent avec `git clone`, sans recopier les scripts à la main, et tu gardes l'historique.

## Étape 3 — Installer les outils (tant que la VM a Internet)
En root, sur chaque VM :

```bash
apt update
apt install -y git
git clone <URL_DE_TON_DEPOT>
```

Sur le client, ajoute `nmap` et `curl` (pour les tests). Sur le serveur, ajoute `openssh-server` s'il manque. Sur la passerelle, ajoute `nftables` et `tcpdump`.

**Pourquoi :** une fois sur un réseau interne, le client et le serveur n'auront plus Internet.

## Étape 4 — Configurer les adresses
Sur chaque VM, dans le dossier `zero-trust-nac` :

```bash
bash network/setup/client.sh    # sur Client_test
bash network/setup/server.sh    # sur Serveur_test
bash network/setup/gateway.sh   # sur Passerelle_Debian
```

**Ce que font les scripts :** ils sauvegardent `/etc/network/interfaces`, puis écrivent des adresses fixes. Fixes, car les règles de pare-feu visent des IP précises.

Éteins ensuite les VM (`poweroff`).

## Étape 5 — Brancher les câbles virtuels
VirtualBox → Configuration → Réseau :

| VM | Carte 1 | Carte 2 | Carte 3 |
|---|---|---|---|
| Client_test | Réseau interne `reseau_client` | — | — |
| Serveur_test | Réseau interne `reseau_serveur` | — | — |
| Passerelle_Debian | Réseau interne `reseau_client` | Réseau interne `reseau_serveur` | NAT |

**Attention :** l'ordre compte. Carte 1 = `enp0s3`, carte 2 = `enp0s8`, carte 3 = `enp0s9`. Vérifie les noms avec `ip -br link`.

## Étape 6 — Tester
Démarre la passerelle en premier.

| Sur | Commande | Ce que ça prouve |
|---|---|---|
| Passerelle | `ip -br addr` | Les adresses sont en place |
| Passerelle | `cat /proc/sys/net/ipv4/ip_forward` (doit afficher `1`) | Le routage est actif |
| Client | `ping -c 3 192.168.10.1` | Le câble côté client fonctionne |
| Client | `ping -c 3 192.168.20.2` | Le trajet complet fonctionne |
| Passerelle | `tcpdump -ni enp0s3 icmp` pendant le ping | Les paquets traversent bien la passerelle |

## En cas de problème
- **`ping 192.168.10.1` échoue :** nom du réseau interne différent, ou cartes dans le mauvais ordre.
- **La passerelle répond mais pas le serveur :** vérifie `ip_forward`, puis `ip route` sur le serveur (il doit indiquer `default via 192.168.20.1`).
- **Revenir en arrière :** `cp /etc/network/interfaces.bak /etc/network/interfaces`, puis `reboot`.
