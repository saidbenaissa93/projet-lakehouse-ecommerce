# Guide des indicateurs

| Relation | Une ligne par | Usage |
|---|---|---|
| fact_ventes | paire order_id et order_item_id | Articles, catégories, vendeurs, frais de port |
| fact_commandes | order_id | Montants payés, comparaison des dates, rapprochement |
| dim_client | customer_unique_id | Dernière ville connue, tous statuts confondus |
| dim_date | jour entre première et dernière commande | Calendrier continu, lundi = 1 |
| dim_produit, dim_seller | produit ou vendeur | Libellés et attributs |
| kpi_mensuels | mois d’achat et État du client | Commandes livrées uniquement |
| features_reachat | client éligible | Première commande livrée et cible à 90 jours |

**Exemple de comptage.** Une commande contient deux articles de 60 et 40 R$, avec 10 R$ de port. Deux règlements de 80 et 30 R$ couvrent les 110 R$ dus. En recopiant 110 sur chaque article puis en sommant, on obtiendrait 220 R$. Ici les articles totalisent 100 R$ et fact_commandes porte une seule fois les 110 R$. Le nombre de paiements et le nombre maximal d’échéances sont deux mesures distinctes.

Le GMV est la valeur brute des articles livrés hors transport, en réaux brésiliens. Les commissions, remboursements et coûts ne sont pas déduits. Un écart de paiement est à examiner avant interprétation. Les commandes sans article ou paiement restent visibles avec des montants manquants. Pour les répartitions historiques, utiliser l’État de la commande. Les clés sources de clients, produits, traductions et vendeurs sont supposées uniques.

## Power BI

Importer le CSV kpi_mensuels en nommant la table kpi_mensuels ou se connecter à MARTS.KPI_MENSUELS. Choisir le séparateur virgule et la convention décimale anglaise. Créer chaque mesure séparément.

~~~dax
Ventes BRL = SUM(kpi_mensuels[gmv])
Commandes = SUM(kpi_mensuels[orders_delivered])
Panier BRL = DIVIDE([Ventes BRL], SUM(kpi_mensuels[orders_priced]))
Taux retard = DIVIDE(SUM(kpi_mensuels[late_orders]), SUM(kpi_mensuels[dated_orders]))
~~~

Filtrer par month_start et customer_state. Utiliser les ratios de sommes pour conserver la pondération entre États. Pour le détail, relier les dimensions aux faits par des relations un-à-plusieurs à sens unique. Éviter une jointure directe entre les deux faits pour les montants.

## Réachat

La cible vaut 1 si le client a une autre commande livrée dont la date d’achat tombe dans les 90 jours suivant le premier achat livré, jour 90 inclus. Deux commandes distinctes le même jour comptent, avec départage par identifiant. L’observation s’arrête au dernier jour d’achat d’une commande livrée. Les clients dont le suivi serait incomplet sont exclus.

Le script sépare chronologiquement les premières commandes à 70 % de la plage des dates éligibles. Une marge de 90 jours évite de construire les cibles d’apprentissage avec des achats de la période d’évaluation. Imputation, standardisation et encodage des États sont ajustés sur l’apprentissage. Seuls le montant, le port, le nombre d’articles et l’État entrent dans la régression. L’identifiant et la date ne sont pas fournis au modèle.

L’analyse porte sur des commandes dont le statut final est connu. Cela limite son usage en temps réel. Un usage opérationnel demanderait une date de disponibilité du statut, un historique complet des retours et une fenêtre de suivi vérifiée. Le générateur de démonstration tire les clients au hasard. Les scores simulés illustrent le protocole et ne mesurent pas la fidélité de la clientèle Olist.
