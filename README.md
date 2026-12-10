# Olist | Ventes, livraisons et réachat à 90 jours

**[Saïd Benaissa](https://github.com/saidbenaissa93) et [Mehdi Aït-Mesbah](https://github.com/mehdiaitmesbah)** · Projet en binôme · [Dépôt commun](https://github.com/saidbenaissa93/projet-lakehouse-ecommerce)

Comment suivre les ventes sans compter deux fois les paiements, puis étudier le retour des clients ? Ce projet transforme les données de la marketplace brésilienne Olist en tables analytiques avec SQL et dbt. Le même ensemble de modèles cible DuckDB en local et Snowflake dans le cloud.

[Tableau de bord à télécharger](docs/dashboard.html) · [Notebook exploratoire](tables_explore.ipynb) · [Modèle et mesures Power BI](docs/modele.md) · [Infrastructure Snowflake](docs/cloud.md)

![Démonstration sur données simulées](docs/apercu.png)

## D'où viennent les chiffres ?

Le notebook initial explore neuf fichiers [Olist sur Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Ses sorties enregistrées indiquent **99 441 commandes, 112 650 articles et 103 886 lignes de paiement**. Les CSV originaux ne sont pas redistribués. Sept fichiers alimentent les modèles actuels. Les avis et la géolocalisation détaillée restent dans le notebook.

La démo autonome utilise des données simulées reproductibles. Ouvrir docs/dashboard.html dans un navigateur pour filtrer les mois et les États, même sans installer Python.

## Reproduire la démo

À la racine du dépôt, avec Python 3.11 sur macOS ou Linux, exécuter les commandes suivantes. Sous Windows, activer l’environnement avec .venv/Scripts/Activate.ps1 dans PowerShell.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-ml.txt
python scripts/pipeline.py
python scripts/reachat.py
~~~

Ouvrir exports/demo/dashboard.html. Les fichiers kpi_mensuels.csv, features_reachat.csv et scores.json sont produits dans le même dossier. Chaque exécution reconstruit la base locale du mode choisi.

Pour analyser les vrais fichiers, décompresser les CSV Kaggle directement dans data/ puis lancer les commandes suivantes.

~~~bash
python scripts/pipeline.py --data data
python scripts/reachat.py --mode olist
~~~

Les sorties réelles vont dans exports/olist/. Le notebook nécessite les neuf CSV et un environnement Jupyter avec pandas.

## Architecture

~~~mermaid
flowchart LR
  A[CSV ou simulation] --> B[DuckDB]
  C[Terraform] --> D[Snowflake]
  E[CSV chargés dans RAW] --> D
  B --> F[dbt SQL]
  D --> F
  F --> G[Articles et commandes]
  G --> H[Indicateurs mensuels]
  G --> I[Réachat à 90 jours]
  H --> J[HTML ou Power BI]
  I --> K[Régression logistique]
~~~

**Deux niveaux de détail.** Le montant payé reste dans [fact_commandes](lakehouse_dbt/models/marts/fact_commandes.sql). Une commande de trois articles y apparaît une seule fois. [fact_ventes](lakehouse_dbt/models/marts/fact_ventes.sql) conserve les trois lignes pour les analyses par produit et vendeur. Les montants et le fret sont séparés.

**Livraisons.** Les indicateurs couvrent les commandes livrées, par mois d’achat et État au moment de la commande. Le taux de retard exclut les dates manquantes et compare les jours civils.

**Réachat.** Une [régression logistique](scripts/reachat.py) compare les probabilités de réachat à une référence constante. L’évaluation chronologique mesure l’AUC-ROC, la précision moyenne et le score de Brier. Sur la simulation, l’AUC de 0,531 sur 73 clients reste proche du hasard. Les identités y sont tirées aléatoirement. [Protocole et limites](docs/modele.md).

## Intégration continue

Le workflow GitHub Actions construit les 14 modèles sur DuckDB, lance les contrôles dbt déjà présents sur les clés, exécute le modèle Python et conserve les exports de démonstration. Il ne requiert aucun secret Snowflake. Les fichiers Terraform et le profil cloud sont proposés pour un environnement séparé. Les mesures DAX sont fournies pour construire un rapport Power BI.
