# Exploitation Snowflake

Le parcours local fonctionne indépendamment de Snowflake. Le parcours cloud demande un compte existant. Le code Terraform cible le fournisseur Snowflake 2.x et crée LAKEHOUSE_WH, LAKEHOUSE_DB, RAW, STAGING et MARTS. Le rôle de provisionnement est fourni par l’opérateur. Les rôles et droits sont administrés séparément.

1. Définir TF_VAR_snowflake_organization_name, TF_VAR_snowflake_account_name, TF_VAR_snowflake_user, TF_VAR_provisioning_role et configurer l’authentification du fournisseur via l’environnement, par exemple SNOWFLAKE_PASSWORD si ce mode est autorisé.
2. Dans terraform/, lancer terraform init puis terraform plan. Pour une installation existante, conserver l’état, vérifier la migration depuis la version 0.94 et examiner toute recréation avant application. Le warehouse est initialement suspendu et se suspend après 60 secondes d’inactivité.
3. Charger les sept CSV indiqués dans scripts/pipeline.py sous les noms de tables RAW du fichier sources.yml. Utiliser les en-têtes du CSV comme noms de colonnes Snowflake non quotés, les identifiants et codes postaux en texte, les champs vides en NULL. Les montants utilisent le point décimal. La démo Python charge uniquement DuckDB.
4. Accorder au rôle dbt USAGE sur le warehouse, la base et RAW, SELECT sur les tables RAW et les droits de création de tables et vues dans les schémas de sortie. Précréer DEV_OLIST_STAGING et DEV_OLIST_MARTS ou autoriser leur création. Pour prod, utiliser STAGING et MARTS.
5. Dans un environnement Python séparé, installer dbt-snowflake puis copier profiles/snowflake.example.yml dans un dossier privé sous le nom profiles.yml. Définir SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_ROLE et SNOWFLAKE_PRIVATE_KEY_PATH. Dans lakehouse_dbt/, lancer dbt build --profiles-dir /chemin/vers/dossier --target dev. Utiliser prod seulement pour une publication volontaire.

La CI exécute le parcours local. Aucun déploiement cloud automatique. L’adaptateur Snowflake et Terraform doivent être validés sur votre compte avant migration.
