\# Book World – Pipeline de données et API



Projet de certification RNCP 37827 (Bloc 1).



Book World est une librairie en ligne qui vend à l'international. L'objectif est de répondre à la question : \*\*quel chiffre d'affaires réalisons-nous par pays ?\*\*



Le projet :

\- collecte 4 sources de données (CSV, base SQLite, scraping web, API de taux de change) ;

\- nettoie et enrichit les données ;

\- calcule les ventes par pays en livres sterling et en euros ;

\- stocke les résultats dans une base SQLite conforme au RGPD (sans nom ni prénom des clients) ;

\- expose les résultats via une API Flask protégée par une clé API.





\## Structure des fichiers



| Fichier | Rôle |

|---|---|

| `pipeline.py` | Pipeline ETL : extraction, nettoyage, agrégation et chargement |

| `api.py` | API Flask qui expose les ventes par pays |

| `sales\_raw.csv` | Source 1 : ventes brutes |

| `bookworld\_reference.db` | Source 2 : base SQLite de référence (pays, canaux) |

| `bookworld\_final.db` | Base finale créée par le pipeline |

| `queries.sql` | Requêtes SQL sur la base de référence |

| `schema\_final.sql` | Schéma de la base finale |

| `schema\_final.png` | Diagramme de la base finale |

| `requirements.txt` | Librairies Python nécessaires |

| `.env.example` | Modèle du fichier `.env` qui contient la clé API |

| `.gitignore` | Fichiers exclus de GitHub (dont `.env`) |





\## Installation



1\. Installer les librairies :



```

pip install -r requirements.txt

```



2\. Créer le fichier `.env` à partir du modèle :



```

copy .env.example .env

```



3\. Ouvrir `.env` et remplacer la valeur par votre propre clé API :



```

API\_KEY=votre\_cle\_secrete

```



Le fichier `.env` n'est pas publié sur GitHub : chaque utilisateur crée sa propre clé.





\## Lancer le pipeline



```

python pipeline.py

```



Le pipeline :

1\. \*\*extrait\*\* les 4 sources (`extract()`) : le fichier `sales\_raw.csv`, la table `countries` de `bookworld\_reference.db`, les prix des livres scrapés sur books.toscrape.com et le taux de change GBP → EUR de l'API Frankfurter ;

2\. \*\*nettoie et agrège\*\* les données (`transform()`) : conversion des prix en nombres, jointures entre ventes, livres et pays, ajout du nom manquant pour NL (Netherlands), calcul du chiffre d'affaires en £ et en €, agrégation par pays et suppression des noms et prénoms des clients (RGPD) ;

3\. \*\*charge\*\* les tables `sales\_clean` et `sales\_by\_country` dans `bookworld\_final.db` (`load()`).



Le message `Pipeline terminé` s'affiche à la fin.



Remarque : le taux de change GBP → EUR est récupéré le jour de l'exécution, donc les montants en euros peuvent varier légèrement d'une exécution à l'autre.





\## Lancer l'API



Le pipeline doit avoir été exécuté avant (la base `bookworld\_final.db` doit exister).



```

python api.py

```



L'API démarre sur `http://127.0.0.1:5000`. La fenêtre du terminal doit rester ouverte pendant l'utilisation.



Remarque : `debug=True` est utilisé uniquement pour le développement en local. En production, il faudrait utiliser `debug=False`.





\## Documentation de l'API



\### Authentification



Les routes protégées demandent la clé API dans l'en-tête HTTP `X-API-Key`. Sans clé ou avec une clé incorrecte, l'API répond `401`.



\### Routes disponibles



| Route | Méthode | Clé API | Description |

|---|---|---|---|

| `/health` | GET | Non | Vérifie que l'API fonctionne |

| `/sales-by-country` | GET | Oui | Ventes de tous les pays |

| `/sales-by-country/<country\_code>` | GET | Oui | Ventes d'un seul pays (ex. `FR`, minuscules acceptées) |



\### Exemples



Vérifier que l'API fonctionne :



```

curl.exe http://127.0.0.1:5000/health

```



Réponse :



```json

{"status": "ok"}

```



Ventes de la France :



```

curl.exe -H "X-API-Key: votre\_cle\_secrete" http://127.0.0.1:5000/sales-by-country/FR

```



Réponse :



```json

\[

&#x20; {

&#x20;   "country\_code": "FR",

&#x20;   "country\_name": "France",

&#x20;   "total\_orders": 56,

&#x20;   "total\_quantity": 130,

&#x20;   "total\_revenue\_gbp": 3979.2,

&#x20;   "total\_revenue\_eur": 4755.54,

&#x20;   "avg\_order\_eur": 84.92

&#x20; }

]

```



\### Codes de réponse



| Code | Signification |

|---|---|

| `200` | Succès |

| `401` | Clé API manquante ou invalide (`{"error": "cle API invalide"}`) |

| `404` | Pays introuvable (`{"error": "pays introuvable"}`) |

