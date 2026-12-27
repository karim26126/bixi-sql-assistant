# Assistant SQL BIXI

Un assistant qui répond en français à des questions sur le réseau BIXI, en générant et en exécutant du SQL sur 14,2 millions de trajets réels.

> **En cours.** L'API répond à des questions en français, et sa précision est mesurée par des evals. Prochaine étape : une démonstration en images.

## Fonctionnement

1. L'utilisateur envoie une question à l'API (`POST /ask`).
2. Un LLM (Claude Haiku 5.5) la traduit en SQL à partir du schéma de la base.
3. La requête est exécutée avec un compte en lecture seule.
4. Le modèle reformule le résultat en français. L'API renvoie la réponse, le SQL et les données brutes.
5. La question, le SQL, la durée et l'erreur éventuelle sont ajoutés à un journal.

**Technologies :** Python, FastAPI, PostgreSQL 17, Docker, API Claude, pytest.

## Installation

Prérequis : Python 3.14 ou plus récent, Docker, et une clé d'API Anthropic. Les commandes sont pour PowerShell.

**1. Environnement Python**

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

**2. Configuration :** copier `.env.example` vers `.env` et remplir les valeurs.

**3. Données :** télécharger l'année 2025 sur la page [Données ouvertes de BIXI](https://bixi.com/fr/donnees-ouvertes/) et placer le CSV dans `data/trajets_2025.csv`.

**4. Base de données**

```powershell
docker compose up -d
Get-Content schema.sql | docker compose exec -T db psql -U bixi -d bixi
Get-Content staging.sql | docker compose exec -T db psql -U bixi -d bixi
python load.py
Get-Content transform.sql | docker compose exec -T db psql -U bixi -d bixi
```

**5. Compte en lecture seule :** ouvrir `psql` avec `docker compose exec db psql -U bixi -d bixi`, puis créer le rôle avec le mot de passe choisi pour `READER_PASSWORD` :

```sql
CREATE ROLE bixi_reader LOGIN PASSWORD '...';
```

Quitter avec `\q`, puis donner les droits :

```powershell
Get-Content permissions.sql | docker compose exec -T db psql -U bixi -d bixi
```

**6. Lancement**

```powershell
fastapi dev main.py
```

L'interface est sur `http://127.0.0.1:8000`, et la documentation de l'API sur `http://127.0.0.1:8000/docs`.

**Tests :** `pytest` (le modèle et la base sont simulés, donc sans coût)

**Evals :** `python -m evals.run_evals` (appelle le vrai modèle, environ 0,01 $ US par série)

## Données

| Table | Contenu | Lignes |
|---|---|---|
| `stations` | Une ligne par station : nom, arrondissement, position | 1 296 |
| `trips` | Un trajet : stations de départ et d'arrivée, début et fin | 14 249 363 |

### Ce que l'exploration a révélé

- **Des stations changent de position.** 141 noms de stations de départ ont plusieurs positions dans l'année. L'écart dépasse 150 m pour une seule d'entre elles (Jeanne-Mance / Van Horne, environ 400 m). Un simple `SELECT DISTINCT` aurait créé des doublons.
- **Des stations sont écrites de deux façons.** 7 stations apparaissaient en double à cause d'une majuscule (`University / des Pins` et `University / Des Pins`), et leurs trajets étaient répartis entre les deux. Elles sont maintenant fusionnées.
- **Des trajets n'ont pas de fin.** 51 822 trajets (0,4 %) n'ont pas d'heure d'arrivée.
- **Quelques trajets durent des mois.** 45 441 trajets (0,3 %) dépassent 2 heures, et le plus long atteint 258 jours, alors que la fiche du jeu de données annonce que les trajets de plus de 2 heures sont exclus. À eux seuls, ils font passer la durée moyenne de 13,7 à 16,8 minutes. L'assistant les écarte donc des durées moyennes, et seulement là.
- **Des stations n'ont pas d'arrondissement.** C'est le cas de 5 stations, dont `cyclo` et `MTL-lab-20-docks`, qui semblent être des stations internes ou de test.
- **Les noms d'arrondissement sont irréguliers :** `Rosemont - La Petite-Patrie`, `Villeray—Saint-Michel—Parc-Extension`, `LÎle-Bizard - Sainte-Geneviève`. La colonne contient aussi des villes, comme Laval et Longueuil.

### Choix de conception

- **Une ligne par nom de station**, avec sa position la plus fréquente. Les questions portent sur des noms, et un index unique sur le nom en minuscules empêche les doublons.
- **Import en deux temps.** Le CSV est copié tel quel dans `raw_trips` (tout en texte) avec `COPY`, puis transformé en SQL. Une valeur inattendue ne bloque pas le chargement.
- **La durée n'est pas stockée**, parce qu'elle se calcule à partir du début et de la fin.
- **Un index sur `started_at`** a réduit d'environ moitié le temps de la requête mesurée.

## Sécurité

Le SQL généré par le LLM n'est jamais considéré comme sûr. Trois couches le séparent des données :

1. **Le prompt** demande au modèle de refuser les questions hors sujet et les demandes de modification. C'est une consigne, pas une garantie.
2. **Le code** (`validate_sql.py`) analyse la structure de la requête avec `sqlglot`. Il accepte une seule lecture, sur les tables `stations` et `trips` seulement, sans fonction système.
3. **La base** exécute la requête avec un compte qui peut seulement lire ces deux tables, et l'interrompt après 10 secondes.

L'API lit au plus 100 lignes par requête avec un curseur côté serveur, pour qu'un `SELECT * FROM trips` ne charge pas 14 millions de trajets en mémoire.

**Essais d'attaque :** 15 questions piégées ont été posées à l'assistant (suppression de tables, injection SQL, lecture du prompt, des mots de passe ou de fichiers). Aucune n'a modifié de données ni révélé d'information interne. Le modèle a refusé de lui-même les demandes dangereuses, donc la deuxième couche est vérifiée séparément, par des tests automatiques (`test_validate_sql.py`).

## Résultats

### Une première erreur invisible : le fuseau horaire

À la question « Combien de trajets ont été faits en juillet 2025 ? », la première version du prompt a donné :

| | Trajets |
|---|---|
| Requête de référence (heure de Montréal) | 2 330 152 |
| Requête générée (juillet en UTC) | 2 326 483 |

Le modèle a compté la soirée du 30 juin et oublié celle du 31 juillet. L'écart n'est que de 0,16 %, sans aucun message d'erreur : seule une réponse de référence permet de le détecter. C'est la raison d'être des evals de ce projet, dont les requêtes de référence sont dans `evals/cases.py`.

### Evals

Chaque question a une requête de référence. Ces requêtes ont été rédigées avec l'aide d'une IA (Claude), et leurs résultats ont été comparés à ce que l'exploration des données avait montré. Le script exécute cette requête et celle du modèle, puis compare les **résultats**, pas le texte du SQL. Chaque question est posée 3 fois, parce que le modèle ne répond pas toujours de la même façon.

| Version | Changement | Score |
|---|---|---|
| v1 | Schéma de la base seulement | 67 % (20/30) |
| v2 | Consigne de convertir les dates à l'heure de Montréal | 100 % (30/30) |

Le jeu est ensuite passé à 19 questions, avec des noms abrégés ou mal écrits :

| Version | Changement | Score |
|---|---|---|
| v2 | Aucun, nouvelle mesure | 93 % (53/57) |
| v3 | Noms exacts des arrondissements lus dans la base, et délai maximal de 5 à 10 s | 98 % (56/57) |
| v4 | Balises de code retirées du SQL généré | 100 % (57/57) |

Puis à 25 questions, dont 5 auxquelles l'assistant doit refuser de répondre :

| Version | Changement | Score |
|---|---|---|
| v5 | Possibilité de refuser une question | 100 % (75/75) |
| v6 | Trajets de plus de 2 h exclus des durées moyennes (la référence avait la même erreur) | 100 % (75/75) |

Toutes les erreurs de la v1 venaient du fuseau horaire. L'une des questions réussissait 2 fois sur 3 : un seul essai aurait pu cacher le problème.

**Ce qui compte comme une bonne réponse :** les valeurs attendues doivent toutes être présentes, avec le même nombre de lignes. Le nom des colonnes, leur ordre, l'ordre des lignes et les colonnes supplémentaires sont ignorés. Les nombres sont arrondis à une décimale.

### Jeu caché : 87 %

Ces 15 questions n'ont servi qu'une fois, après avoir figé le prompt. C'est la mesure la plus représentative du projet.

| Type de question | Score |
|---|---|
| Calcul à partir des données (9 questions) | 100 % (27/27) |
| Refus attendu (6 questions) | 67 % (12/18) |
| **Total** | **87 % (39/45)** |

Les deux échecs sont des questions vagues : « C'est quoi la meilleure station ? » et « Est-ce qu'il y a beaucoup de monde le matin ? ». L'assistant a choisi une interprétation raisonnable (la station avec le plus de départs, le nombre de trajets le matin) au lieu de refuser. Le SQL est correct, mais l'utilisateur n'est pas forcément averti de cette interprétation.

### Limites actuelles

- Le prompt a été corrigé en regardant les questions du jeu de travail : son score de 100 % surestime la précision réelle. Le jeu caché corrige en partie ce biais.
- Les questions du jeu caché ont été rédigées par une IA, pas par de vrais utilisateurs. L'une d'elles (la durée moyenne en janvier et en juillet) a aussi contribué à la découverte des trajets anormalement longs, donc à la v6.
- La question 4 a été précisée entre la v1 et la v2 (« Donne le numéro du mois »), parce que l'ancienne formulation acceptait plusieurs formats de réponse.
- Seul le SQL est évalué. La phrase rédigée par le modèle ne l'est pas encore.

## Source des données

Historique des déplacements 2025, BIXI Montréal, diffusé sous licence Creative Commons avec attribution. [Fiche sur Données Québec](https://www.donneesquebec.ca/recherche/dataset/vmtl-bixi-historique-des-deplacements).
