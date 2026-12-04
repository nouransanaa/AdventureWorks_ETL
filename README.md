# AdventureWorks – Business Intelligence Solution

## 1. Présentation du projet

Ce projet consiste à concevoir une solution de Business Intelligence basée sur la base de données AdventureWorks.

L'objectif est d'exploiter les données de l'entreprise afin d'analyser trois domaines métier :

- **Sales Performance** : analyse des ventes et du chiffre d'affaires.
- **Purchasing Performance** : analyse des achats et des fournisseurs.
- **Inventory & Stock Management** : suivi des stocks et identification des produits nécessitant un réapprovisionnement.

La solution permet de transformer les données opérationnelles en informations utiles à la prise de décision grâce à un Data Warehouse et des tableaux de bord interactifs.

## 2. Architecture du projet

```text
AdventureWorks (Source Database)
             |
             v
       Data Extraction
             |
             v
    Data Transformation
       (Python / Pandas)
             |
             v
       Data Loading
             |
             v
      PostgreSQL
      (Data Warehouse)
             |
             v
          Power BI
             |
             v
    Interactive Dashboards
```

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Développement du pipeline ETL |
| Pandas | Manipulation et transformation des données |
| SQLAlchemy | Connexion à PostgreSQL |
| PostgreSQL 17 | Stockage du Data Warehouse |
| SQL | Requêtes et validation des données |
| Power BI | Création des tableaux de bord |
| Git / GitHub | Gestion du code source |

## 4. Structure du projet

```text
entreprise_bi/
│
├── AdventureWorks_ETL/
│   ├── config/
│   │   └── database.py
│   │
│   ├── scripts/
│   │   ├── extract.py
│   │   ├── transform.py
│   │   ├── load.py
│   │   ├── validate.py
│   │   └── pipeline.py
│   │
│   ├── logs/
│   │   └── etl.log
│   │
│   ├── .env
│   └── requirements.txt
│
├── README.md
└── .gitignore
```

## 5. Prérequis

Avant de commencer, installer :

- Python 3.11 ou une version compatible avec les dépendances du projet.
- PostgreSQL 17.
- pgAdmin ou un autre outil de gestion PostgreSQL.
- Git.
- Power BI Desktop.

La base de données source AdventureWorks doit être restaurée dans PostgreSQL avant l'exécution du pipeline.

## 6. Installation et configuration

### Étape 1 – Cloner le dépôt

```bash
git clone URL_DU_DEPOT
cd entreprise_bi
```

### Étape 2 – Accéder au projet ETL

```bash
cd AdventureWorks_ETL
```

### Étape 3 – Créer un environnement virtuel

Avec Python :

```bash
python -m venv .venv
```

Activer l'environnement sous Windows :

```powershell
.venv\Scripts\activate
```

### Étape 4 – Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 5 – Configurer les variables d'environnement

Créer un fichier `.env` dans le dossier `AdventureWorks_ETL`.

Renseigner les paramètres de connexion PostgreSQL selon les noms de variables utilisés dans `config/database.py`.

Exemple de paramètres :

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=enterprise_bi
DB_USER=your_username
DB_PASSWORD=your_password
```

**Important :** ces noms sont un exemple. Ils doivent correspondre exactement à ceux attendus par le fichier de configuration du projet.

Ne jamais publier les identifiants de connexion sur GitHub.

## 7. Exécution du pipeline ETL

Le pipeline est organisé en quatre étapes principales :

1. **Extraction** : récupération des données depuis les tables sources AdventureWorks.
2. **Transformation** : nettoyage, préparation et structuration des données avec Pandas.
3. **Chargement** : insertion et mise à jour des données dans le Data Warehouse PostgreSQL.
4. **Validation** : vérification des volumes et de l'intégrité des données.

Pour exécuter le pipeline depuis le dossier `AdventureWorks_ETL` :

```bash
python -m scripts.pipeline
```

Le pipeline exécute les différentes étapes dans l'ordre et génère des informations de suivi dans les logs.

## 8. Modélisation du Data Warehouse

Le Data Warehouse utilise une modélisation dimensionnelle de type **schéma en étoile**.

### Tables de dimensions

- `dim_date`
- `dim_produit`
- `dim_client`
- `dim_fournisseur`
- `dim_territoire`
- `dim_emplacement`

### Tables de faits

- `fact_ventes`
- `fact_achats`
- `fact_stock`

Chaque table de faits permet d'analyser un domaine métier spécifique.

## 9. Connexion à Power BI

1. Ouvrir Power BI Desktop.
2. Sélectionner **Obtenir les données**.
3. Choisir **Base de données PostgreSQL**.
4. Renseigner le serveur et la base de données.
5. Sélectionner le schéma `dw`.
6. Importer les dimensions et les tables de faits nécessaires.
7. Vérifier les relations entre les tables.
8. Construire les indicateurs et les tableaux de bord.

## 10. Indicateurs clés (KPI)

### Sales Performance

- Chiffre d'affaires total.
- Nombre de commandes.
- Quantité totale vendue.
- Panier moyen.

### Purchasing Performance

- Montant total des achats.
- Nombre de commandes d'achat.
- Quantité totale achetée.
- Délai moyen de livraison.

### Inventory & Stock Management

- Quantité totale en stock.
- Nombre de produits en stock.
- Nombre d'emplacements.
- Nombre de produits à réapprovisionner.

## 11. Contrôle de qualité des données

Des contrôles sont réalisés pour vérifier :

- Les volumes de données chargés.
- L'unicité des clés primaires.
- L'intégrité référentielle entre les faits et les dimensions.
- La cohérence des données de stock.

## 12. Sécurité et bonnes pratiques

- Ne pas versionner le fichier `.env`.
- Ne jamais publier de mots de passe.
- Utiliser un fichier `.gitignore`.
- Conserver les scripts ETL séparés selon leurs responsabilités.
- Documenter les modifications apportées au projet.

## 13. Résultat attendu

À la fin du processus, le projet fournit un Data Warehouse PostgreSQL alimenté par un pipeline ETL Python et exploitable dans Power BI pour analyser les ventes, les achats et les stocks.

---

**Projet académique – Business Intelligence**

**Source de données :** AdventureWorks  
**Data Warehouse :** PostgreSQL  
**ETL :** Python / Pandas  
**Visualisation :** Microsoft Power BI
