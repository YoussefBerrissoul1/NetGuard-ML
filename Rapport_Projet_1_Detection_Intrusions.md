# Projet 1 : Détection d'Intrusions Réseau (Classification)

**Dataset : NSL-KDD**

---

## 1. Objectif du Projet et Contexte Cybersécurité

L'objectif de ce projet est de concevoir un modèle de Machine Learning simple capable de distinguer un trafic réseau normal d'un trafic malveillant (intrusion). Le but ultime est d'analyser ces modèles avec un regard de **Cybersécurité/SOC** en comprenant l'impact des erreurs (Faux Positifs et Faux Négatifs) et la nature des données manipulées.

## 2. Analyse Exploratoire des Données (EDA)

### Compréhension Globale

Le dataset **NSL-KDD** possède la structure suivante (décrite pour les données CSV fournies) :

- **Nombre total d'échantillons** : ~125 973 lignes (pour le set d'entraînement KDDTrain+).
- **Nombre de features** : 41 features descriptives (hors label et difficulté d'attaque).
- **Types de features** :
  - **Numériques (38)** : durée (`duration`), compteurs (`count`, `srv_count`), taux d'erreurs (`serror_rate`), volume de données transférées (`src_bytes`, `dst_bytes`), etc.
  - **Catégorielles (3)** : `protocol_type` (tcp, udp, icmp), `service` (http, ftp, privé, etc.), `flag` (SF, S0, REJ, etc.).
- **Types d'attaques présentes** : DoS, Probe, R2L (Root to Local), U2R (User to Root) regroupant des dizaines de classes fines d'attaques (satan, smurf, neptune, nmap...).

### Distribution des Classes

- La proportion entre trafic **normal** (environ 53%) et **malveillant** (environ 47%) n'est globalement pas très déséquilibrée dans NSL-KDD pour une classification binaire (0 ou 1) de base.
- **Déséquilibre Eventuel** : Cependant, si nous regardions les attaques spécifiques finement, il y a un **très fort déséquilibre parmi les sous-classes d'attaque**. Les attaques de type **DoS (Denial of Service)** et **Probe (Scan)** sont la vaste majorité de toutes les attaques, tandis que les anomalies complexes de types **R2L** et **U2R** (qui sont les plus graves, par exemple des Buffer Overflows ou exploits pour prendre une IP root) sont noyées dans la masse (moins de 2%).
- **Impact sur le Modèle** : Les classifieurs auront naturellement tendance à bien détecter les attaques DoS massives, mais risquent de très mal performer sur les classes quasi absentes (R2L, U2R) via un faux sentiment de haute précision globale. L'accuracy globale (précision du modèle complet) sera haute, ce qui est très trompeur dans un SIEM/SOC.

### Analyse des Features et Lien avec le Comportement Réseau

- **Features les plus discriminantes** : Les compteurs de connexions de même adresse IP (comme `count` ou `srv_count`), l'état de la connexion TCP (`flag`, souvent identifiant un SYN `S0` ou un rejet de connexion `REJ`), et la taille d'information envoyée (`src_bytes`/`dst_bytes`) sont critiques pour identifier les anomalies (ex: Un grand volume de flux simultanés pour attaquer un service).
- **Features peu informatives/redondantes** : `num_outbound_cmds` est la plupart du temps vide ou vaut 0. Il y a aussi une forte corrélation entre les types d'erreurs locales `serror_rate` et les types d'hôtes cibles.

---

## 3. Implémentation : Modélisation et IA (Livrables IA)

Le script et les notebooks entraînent les trois modèles sur 80 % de KDDTrain+ et réservent les 20 % restants à la validation. Le test porte sur les 22 544 connexions de KDDTest+.

1. **Régression Logistique (Logistic Regression)** : Utilisé comme *baseline* (modèle de référence). Rapide et très interprétable, mais peinant à gérer les relations non-linéaires complexes des features du réseau.
2. **Forêt Aléatoire (Random Forest) (Notre choix recommandé)** : Ce modèle excelle sur les données tabulaires de sécurité réseau. Il utilise des arbres de décision, ne nécessite pas de normalisation parfaite et propose globalement une vision de l'importance des variables. Sur KDDTest+, son rappel atteint 62,29 % et sa précision 96,79 %.
3. **SVM Linéaire (Support Vector Machine)** : L'objectif d'un SVM est de trouver la marge maximale entre le trafic légitime et malveillant. Malheureusement, sur un tel volume de données corrélées, le SVM a grandement du mal à converger en temps réel, ou peine face à un Random Forest.

Les "Résultats" techniques : Les matrices de confusion ont été générées dans le dossier `results`.

---

## 4. Réponses Centrales : Problématiques d'un SOC Réel (Cybersécurité)

### ❓ Quelles attaques sont les plus difficiles à détecter ?

Les attaques **U2R (User to Root)** et **R2L (Root to Local)** sont de très loin les plus difficiles à détecter sur le réseau.

- **Pourquoi ?** Parce que l'empreinte réseau de la charge utile (payload) ressemble très souvent de près à un trafic administrateur parfaitement légitime. Un exploit critique (U2R) ou un bruteforce FTP intelligent avec rebond SSH a une faible volumétrie de paquets. Les modèles probabilistes se focalisent sur l'énorme volume des attaques Scan et DoS massives. Les attaques ciblant directement les applications sont souvent cachées au sein de requêtes standard.

### ❓ Pourquoi certains Faux Positifs (FP) sont inévitables ?

Dans un **Centre de Cybersécurité Opérationnelle (SOC)**, un Faux Positif est inévitable pour plusieurs raisons techniques et métier majeures :

1. **La Frontière Floue et La Dynamique du Trafic (Anomalies Légitimes)** : Un administrateur peut décider à tout moment de lancer un scan de vulnérabilités via Nmap de manière routinière ou inattendue sur le réseau interne, ce que le système identifiera immédiatement comme un trafic malicieux "Probe". De même, la sauvegarde d'un grand volume de bases de données à 3h du matin sur de nouveaux ports peut créer des Faux Positifs pour `src_bytes`.
2. **Évolutions Technologiques** : Les datacenters (Zero-Trust, Micro-services Kubernetes, Cloud dynamique) créent un comportement asymétrique qui casse souvent les schémas d'entraînement des architectures "statiques" comme NSL-KDD. Sans mise à jour continue, un réseau innovant est un réseau "suspect".

### ❓ Conséquences dans un SOC pour l'Analyste et Confiance dans un Score IA

L'impact fatal des faux positifs massifs, c'est ce qu'on appelle **L'Alert Fatigue** (L'épuisement d'alerte). Si l'outil d'IA génère 4 000 alertes sur son dashboard en 2 heures et que 99 % sont normales, l'analyste finira par complètement ignorer ce modèle IA (qui perdra donc toute valeur et ratera l'attaque critique qui passera juste derrière). Autrement dit, **Non, on ne peut pas faire aveuglément confiance à l'IA d'Intrusion Detection**, car une machine n'intègre pas le contexte métier de la journée pour décider d'une action immédiate de blocage.

### ❓ Quelles features du Dataset NSL-KDD posent problème dans un outil SOC réel (comme un IDS : Suricata ou Snort) ?

Ce Dataset contient d'anciennes features qui ont extraites offline à l'aide d'outils (comme Zeek). Dans un Firewall Next-Gen (NGFW) moderne ou un IDPS temps-réel avec des flux >10Gbps :

- **L'Inspection Complexe du Contenu (Deep Packet Inspection DPI)** : Extraire logiciellement des attributs applicatifs lourds comme `num_failed_logins` ou `root_shell` à la volée est aujourd'hui impossible sans *SSL/TLS Decryption*. En effet, +90% du flux externe actuel est chiffré (HTTPS port 443). Le NGFW ne verra qu'un payload binaire chiffré. L'IA d'aujourd'hui doit se rabattre sur les métadonnées de flux comme la taille ou chronométrie ou sur un XDR / EDR sur le système hôte, et plus sur l'IDS lui-même pour voir ces variables internes.
- **La Consommation Mémoire des Compteurs** : Le recalcul en temps réel de "taux d'erreur de certains services sur les milliers dernières connexions passées dans les 2 secondes précédentes" utilise intensément les registres rapides de la machine réseau et génère une latence parfois insupportable pour de la production.
