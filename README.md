# SIGASC — Système Intégré de Gestion & Analyse des Clients

> **FR** · Application desktop de gestion de portefeuille client : import de données, audit qualité, scoring de risque explicable, détection d'anomalies et de fraudes, visualisation et export. Architecture orientée objet en couches.
>
> **EN** · Desktop application for client portfolio management: data import, quality auditing, explainable risk scoring, anomaly and fraud detection, visualisation and export. Layered object-oriented architecture.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Tkinter-ttkbootstrap-FF6F61?style=flat-square" alt="ttkbootstrap"/>
  <img src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite"/>
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn"/>
  <img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest"/>
</p>

[🇫🇷 Français](#-français) · [🇬🇧 English](#-english)

---

## 🇫🇷 Français

### 🎯 Objectif

Gérer un portefeuille client ne consiste pas seulement à stocker des fiches : il faut pouvoir
**importer** des données hétérogènes, **vérifier qu'elles sont fiables**, **évaluer le risque** de
chaque client, **repérer les comportements anormaux**, puis **restituer** le tout à des décideurs.

SIGASC couvre cette chaîne complète dans une application desktop autonome — base SQLite embarquée,
aucun serveur à installer.

Le parti pris technique central est l'**explicabilité** : le score de risque n'est pas une boîte noire,
il se décompose composante par composante et chaque contribution est justifiable auprès du client.

### 🔄 Chaîne de traitement

```
📥 Import (CSV / Excel)
      ↓
🔍 Audit qualité ────▶ rapport des anomalies de données, nettoyage
      ↓
💾 Base SQLite ──────▶ Clients · Transactions · Historique des scores
      ↓
📊 Analyse ──────────▶ statistiques descriptives, segmentation
      ↓
🎯 Scoring ──────────▶ score de risque + décomposition explicable
      ↓
🚨 Détection ────────▶ anomalies statistiques · comportementales · fraude
      ↓
📤 Export ───────────▶ PDF · Excel · CSV
```

### 🧩 Modules fonctionnels

| Service | Rôle |
|---|---|
| **`ingest`** | Import de fichiers clients (`data_importer`) |
| **`quality`** | Audit de qualité (`audit_report`) et nettoyage (`data_cleaner`) |
| **`analytics`** | Analyses statistiques (`analyzer`) et visualisations (`visualizer`) |
| **`scoring`** | Calcul du score (`scoring_model`) et son explication (`explain`) |
| **`anomaly`** | Détection d'anomalies et de fraudes (`anomaly_detector`) |
| **`export`** | Export PDF (`pdf_exporter`) et Excel (`excel_exporter`) |
| **`database`** | Accès aux données via le patron **Repository** (`repositories`) |

### 🎯 Modèle de scoring

Le score est calculé par **règles métier pondérées**, chaque composante apportant un nombre de points
borné :

| Composante | Plage de points |
|---|---|
| Âge | 0 – 20 |
| Revenu | 0 – 25 |
| Ancienneté | 0 – 20 |
| *(autres composantes pondérées via `config.SCORING_WEIGHTS`)* | |

La méthode `calculate_score()` renvoie **le score final *et* le détail par composante**. C'est ce qui
rend le résultat défendable : on peut dire à un client non pas « votre score est de 62 », mais
« votre score est de 62, dont 18 pour l'ancienneté et 12 pour le revenu ».

Les pondérations sont externalisées dans `config.py` — les ajuster ne demande aucune modification du
code métier.

### 🚨 Détection d'anomalies

Trois familles de détection, complémentaires :

| Méthode | Ce qu'elle cherche |
|---|---|
| `detect_statistical_anomalies()` | Valeurs aberrantes au sens statistique (écarts à la distribution) |
| `detect_behavioral_anomalies()` | Comportements transactionnels atypiques |
| `detect_fraud_patterns()` | Schémas caractéristiques de fraude |
| `detect_all_anomalies()` | Exécution combinée + `get_anomaly_report()` pour la synthèse |

### 🏗️ Architecture

Séparation stricte des responsabilités en quatre couches — l'interface ne connaît jamais la base
de données directement :

```
main.py                     # Point d'entrée : logger, DB, lancement du GUI
└── src/
    ├── config.py           # Configuration centralisée (dont SCORING_WEIGHTS)
    ├── domain/
    │   └── models.py       # Entités métier : Client · Transaction · ScoreRecord
    ├── services/           # Logique métier (7 services, voir ci-dessus)
    ├── app/gui/
    │   ├── app_gui.py      # Fenêtre principale
    │   ├── theme.py        # Thème ttkbootstrap
    │   └── views/          # 11 vues, toutes dérivées de base_view
    └── utils/              # Logger et utilitaires
```

**Les 11 vues de l'interface :** tableau de bord, clients, import, audit, analyse, visualisation,
scoring, export, paramètres, à propos — chacune héritant de `base_view.py`, qui factorise la structure
commune.

**Entités du domaine** (`dataclass` avec validation post-création) :

| Entité | Champs principaux |
|---|---|
| `Client` | `nom`, `prenom`, `age`, `sexe`, `revenu`, `region`, `anciennete`, `score_initial` |
| `Transaction` | Opérations rattachées à un client |
| `ScoreRecord` | Historique des scores calculés |

### ⚙️ Installation

**Prérequis :** Python 3.10+ (SQLite est inclus dans la bibliothèque standard).

```bash
git clone https://github.com/nathankindo008-dot/systeme-de-gestion-clients.git
cd systeme-de-gestion-clients

python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

### 🚀 Lancer

```bash
python main.py
```

### 🧪 Tests

```bash
pytest                          # lancer la suite de tests
pytest --cov=src                # avec rapport de couverture
```

### 🤖 Assistant IA local (optionnel)

Le projet prévoit une intégration **Ollama** (`ollama`, `langchain-ollama`) pour une assistance
locale, sans envoi de données vers un service externe — un choix pertinent quand on manipule des
données clients.

```bash
ollama serve                    # nécessite Ollama installé localement
```

### 🛠️ Stack technique

| Couche | Technologies |
|---|---|
| Interface | Tkinter + ttkbootstrap |
| Base de données | SQLite (patron Repository) |
| Données & calculs | pandas, NumPy |
| Détection d'anomalies | scikit-learn |
| Visualisation | matplotlib, seaborn |
| Export | fpdf2 (PDF), openpyxl (Excel) |
| Tests | pytest, pytest-cov |
| IA locale | Ollama, langchain-ollama |

---

## 🇬🇧 English

### 🎯 Purpose

Managing a client portfolio is more than storing records: you need to **import** heterogeneous data,
**verify it is trustworthy**, **assess each client's risk**, **spot abnormal behaviour**, and then
**report** all of it to decision-makers.

SIGASC covers that whole chain in a self-contained desktop application — embedded SQLite database,
no server to install.

The central design choice is **explainability**: the risk score is not a black box. It breaks down
component by component, and every contribution can be justified to the client.

### 🔄 Processing chain

```
📥 Import (CSV / Excel) → 🔍 Quality audit → 💾 SQLite → 📊 Analysis
   → 🎯 Scoring (explainable) → 🚨 Anomaly & fraud detection → 📤 Export (PDF / Excel / CSV)
```

### 🧩 Functional modules

| Service | Role |
|---|---|
| **`ingest`** | Client file import (`data_importer`) |
| **`quality`** | Quality auditing (`audit_report`) and cleaning (`data_cleaner`) |
| **`analytics`** | Statistical analysis (`analyzer`) and visualisation (`visualizer`) |
| **`scoring`** | Score computation (`scoring_model`) and explanation (`explain`) |
| **`anomaly`** | Anomaly and fraud detection (`anomaly_detector`) |
| **`export`** | PDF (`pdf_exporter`) and Excel (`excel_exporter`) output |
| **`database`** | Data access through the **Repository** pattern (`repositories`) |

### 🎯 Scoring model

The score is computed from **weighted business rules**, each component contributing a bounded number
of points (age 0–20, income 0–25, tenure 0–20, plus further components weighted via
`config.SCORING_WEIGHTS`).

`calculate_score()` returns **both the final score and the per-component breakdown**. That is what
makes the result defensible: you can tell a client not just "your score is 62", but "your score is 62,
of which 18 comes from tenure and 12 from income".

Weights live in `config.py` — tuning them requires no change to business code.

### 🚨 Anomaly detection

Three complementary detection families: `detect_statistical_anomalies()` for distributional outliers,
`detect_behavioral_anomalies()` for atypical transaction behaviour, and `detect_fraud_patterns()` for
fraud-characteristic patterns. `detect_all_anomalies()` runs them together, with `get_anomaly_report()`
producing the summary.

### 🏗️ Architecture

Strict separation of concerns across four layers — the UI never touches the database directly:

```
main.py                     # Entry point: logger, DB, GUI launch
└── src/
    ├── config.py           # Centralised configuration (incl. SCORING_WEIGHTS)
    ├── domain/models.py    # Business entities: Client · Transaction · ScoreRecord
    ├── services/           # Business logic (7 services)
    ├── app/gui/views/      # 11 views, all deriving from base_view
    └── utils/              # Logger and helpers
```

### ⚙️ Setup & run

```bash
git clone https://github.com/nathankindo008-dot/systeme-de-gestion-clients.git
cd systeme-de-gestion-clients

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python main.py
```

### 🧪 Tests

```bash
pytest
pytest --cov=src
```

> ℹ️ The interface, code comments and generated reports are in **French**.

---

## 🎓 Contexte académique · Academic context

Projet de **Programmation Python Orientée Objet** — **ENSEA Abidjan**, AS3, 2025-2026.
Architecture POO avec plus de 6 classes, conformément au cahier des charges
([énoncé PDF](./Projet_Programmation_Python_ENSEA_2025_2026%20%281%29.pdf)).

## 👤 Auteur · Author

**KINDO Pawentaore Nathan** — ENSEA, Abidjan 🇨🇮
[![GitHub](https://img.shields.io/badge/GitHub-nathankindo008--dot-181717?style=flat-square&logo=github)](https://github.com/nathankindo008-dot)
