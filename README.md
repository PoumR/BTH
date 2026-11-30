# Bibliothèque de quartier

Application web de gestion d'une bibliothèque de quartier, développée avec Django. Les visiteurs consultent le catalogue de livres, les adhérents inscrits réservent des livres et suivent l'avancement de leurs réservations, et les bibliothécaires traitent ces réservations jusqu'au retour du livre.

Projet réalisé en groupe de trois, en dix jours, dans le cadre du brief « Une application de gestion avec Django ».

## 1. Présentation

### Équipe

| Membre | Application développée | Rôle transversal |
|---|---|---|
| Alexia | app catalogue | Modélisation (en commun), mise en forme CSS, présentation finale |
| Mauro | app Users | Modélisation (en commun), commande `charger_donnees` |
| Oussama | app reservation | Modélisation (en commun) , présentation finale |

[Dépôt GitHub](https://github.com/PoumR/BTH.git)

### Vocabulaire du projet

Le brief emploie des termes génériques. Voici leur traduction dans le domaine de la bibliothèque, qui est le vocabulaire utilisé dans le code et dans l'interface.

| Terme du brief | Dans ce projet |
|---|---|
| Catalogue | Le catalogue de livres |
| Élément du catalogue | Un livre : titre, auteur, année, résumé, nombre d'exemplaires, ISBN |
| Catégorie | Un genre littéraire |
| Demande | Une réservation |
| Utilisateur | Un adhérent |
| Information propre au compte | Le numéro d'adhérent (facultatif, absent pour les bibliothécaires) |
| Gestionnaire | Le bibliothécaire |
| États d'une demande | En attente, Acceptée, Refusée, Annulée |

### Fonctionnement en bref

- Un adhérent réserve un livre depuis sa page de détail ; la réservation est créée à l'état « en attente ».
- Il peut annuler sa réservation tant qu'elle est « en attente » ou « prête ».
- Le bibliothécaire fait avancer la réservation : « en attente » → « acceptée » ou « refusée ».
- Règle métier : un livre ne peut pas avoir plus de réservations actives (en attente ou acceptée) que d'exemplaires, et un adhérent ne peut pas avoir plus de trois réservations actives à la fois.

## 2. Stack technique

| Couche | Technologie |
|---|---|
| Langage | Python 3.10 ou supérieur (testé avec Python 3.10.5 et 3.14.6) |
| Framework | Django 5.2 (version LTS), architecture Modèle-Vue-Template |
| Base de données | SQLite, accédée uniquement via l'ORM de Django |
| Interface | Templates Django, HTML et CSS écrit à la main |
| Configuration | Variables d'environnement lues dans un fichier `.env` |

La mise en forme n'utilise pas Tailwind CSS, contrairement à ce que demande le brief. Ce choix est expliqué dans la section des choix techniques.

### Dépendances Python

Toutes les dépendances sont listées dans `requirements.txt`. Le tableau ci-dessous présente les dépendances directes du projet.

| Paquet | Version | Rôle dans le projet |
|---|---|---|
| Django | 5.2.19 | Framework web |
| python-dotenv | 1.2.4 | Lecture des variables de configuration depuis le fichier `.env` |
| django-import-export | 4.4.6 | Correspondance entre les colonnes des fichiers CSV et les modèles, utilisée par la commande `charger_donnees` |

Les autres paquets sont installés automatiquement avec les précédents : asgiref, sqlparse et tzdata avec Django (tzdata fournit la base des fuseaux horaires sous Windows), typing_extensions avec asgiref sous Python 3.10, tablib et diff-match-patch avec django-import-export.

## 3. Installation

### Prérequis

- Python 3.10 ou supérieur
- Git

### Organisation du dépôt

La racine du dépôt contient les fichiers de configuration (`requirements.txt`, `.env.example`, `.gitignore`) et ce README. Le projet Django, avec `manage.py`, se trouve dans le dossier `Bibliothèque_de_quartier/`. Les étapes 1 à 4 se font à la racine du dépôt, l'étape 5 dans le dossier du projet Django.

### Étapes

**1. Cloner le dépôt**

```
git clone https://github.com/PoumR/BTH.git
cd BTH/
```

**2. Créer et activer un environnement virtuel**

Sous Windows :

```
python -m venv .venv
.venv\Scripts\activate
```

Sous macOS ou Linux :

```
python3 -m venv .venv
source .venv/bin/activate
```

Le nom de l'environnement doit rester `.venv`, car c'est ce dossier que le fichier `.gitignore` exclut du dépôt.

**3. Installer les dépendances**

```
pip install -r requirements.txt
```

**4. Créer le fichier `.env`**

Le fichier `.env` n'est pas versionné, car il contient la clé secrète. Copiez le modèle fourni à la racine du dépôt :

Sous Windows :

```
copy .env.example .env
```

Sous macOS ou Linux :

```
cp .env.example .env
```

Puis renseignez les variables :

| Variable | Rôle | Valeur |
|---|---|---|
| `SECRET_KEY` | Clé secrète de Django | Une chaîne aléatoire, générée avec la commande ci-dessous |
| `DEBUG` | Mode débogage | `True` en développement, `False` pour tester en conditions de production |
| `DATABASE_NAME` | Nom du fichier de la base SQLite | `db.sqlite3` |
| `DEFAULT_PASSWORD` | Mot de passe attribué aux comptes de démonstration lors du chargement des données, les fichiers CSV n'en contenant pas | `demo1234`, valeur imposée par le brief |

Pour générer une clé secrète :

```
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**5. Créer la base de données**

```
cd Bibliothèque_de_quartier
python manage.py migrate
```

Cette commande crée le fichier de base de données nommé dans `DATABASE_NAME` et toutes ses tables. La base est vide à ce stade : son remplissage est décrit dans la section suivante.

**6. Créer un compte administrateur**

Les comptes de démonstration n'ont pas accès à l'interface d'administration. Pour consulter les modèles dans `/admin/`, créez un superutilisateur et répondez aux questions posées :

```
python manage.py createsuperuser
```


## 4. Chargement des données

Les données de démonstration sont fournies avec le brief, sous forme de fichiers CSV. Conformément à la consigne des formateurs, aucune donnée n'est versionnée dans le dépôt : le dossier `Bibliothèque_de_quartier/donnees/` y est présent mais vide.

### Copier les fichiers de données

Copiez les fichiers du dossier `donnees/bibliotheque/` du brief dans le dossier `Bibliothèque_de_quartier/donnees/` du projet, sans les renommer ni les modifier. Les fichiers attendus sont :

- `utilisateurs.csv`
- `categories.csv`
- `objets.csv`
- `actions.csv`
- `verifier_donnees.py` [à confirmer]

Les commandes suivantes se lancent depuis le dossier `Bibliothèque_de_quartier/`, avec l'environnement virtuel activé.

### Vérifier les fichiers (facultatif)

Le script fourni avec les données vérifie que les fichiers CSV sont complets et cohérents :

```
python donnees/verifier_donnees.py [à confirmer]
```

### Charger les données

```
python manage.py charger_donnees
```

La commande lit les fichiers CSV et remplit la base dans l'ordre suivant. Chaque fichier est chargé après ceux auxquels il fait référence.

| Ordre | Fichier | Contenu | Fait référence à |
|---|---|---|---|
| 1 | `utilisateurs.csv` | Les comptes (adhérents et bibliothécaires) | Utilisateurs |
| 2 | `categories.csv` | Les genres littéraires | Objets |
| 3 | `objets.csv` | Les livres | Genres |
| 4 | `actions.csv` | Les réservations | Comptes, livres |

### Ce que fait la commande

- **Mot de passe** : la commande s'arrête avec un message d'erreur si `DEFAULT_PASSWORD` est absent ou vide dans le fichier `.env`, avant d'écrire quoi que ce soit en base.
- **Comptes** : l'adresse e-mail de chaque compte sert d'identifiant de connexion. À sa création, chaque compte reçoit le mot de passe défini par `DEFAULT_PASSWORD`, enregistré sous forme hachée par le mécanisme de Django, jamais en clair.
- **Dates** : les dates de création et de modification des réservations sont reprises telles qu'elles figurent dans les fichiers, sans être remplacées par la date du chargement.
- **Relançable** : la commande peut être lancée plusieurs fois sans créer de doublons. Chaque ligne est reconnue par son identifiant : une seconde exécution met à jour les lignes existantes au lieu d'en ajouter. Le mot de passe n'est attribué qu'à la création d'un compte, donc une relance ne réinitialise pas un mot de passe modifié entre-temps.
- **Fichier par fichier** : chaque fichier est importé dans une transaction. Si une erreur survient pendant l'import d'un fichier, aucune ligne de ce fichier n'est enregistrée ; les fichiers déjà importés restent en base.

Les choix techniques de la commande sont justifiés dans la section des choix techniques.

### Comptes de démonstration

Après le chargement, vous pouvez vous connecter avec n'importe lequel des vingt comptes fournis, avec le mot de passe `demo1234`. Pour parcourir l'application, nous recommandons les comptes suivants :

| Rôle | Identifiant (e-mail) | Intérêt pour la démonstration |
|---|---|---|
| Adhérent | `baptiste.picard@exemple.fr` | A déjà des réservations à différents états |
| Bibliothécaire | `gaelle.guillot@exemple.fr` | Accès à l'espace de gestion `/gestion/` |

## 5. Exécution

Les commandes de cette section se lancent depuis le dossier `Bibliothèque_de_quartier/`, avec l'environnement virtuel activé.

### En développement

Avec `DEBUG=True` dans le fichier `.env` :

```
python manage.py runserver
```

L'application est accessible à l'adresse http://127.0.0.1:8000/ et l'interface d'administration à l'adresse http://127.0.0.1:8000/admin/.

### Avec DEBUG = False

Passer `DEBUG=False` dans le fichier `.env` reproduit le comportement d'un serveur de production. Deux changements en découlent :

- **Hôtes autorisés** : Django refuse toute requête dont l'hôte n'est pas listé dans `ALLOWED_HOSTS`. Le projet autorise `127.0.0.1` et `localhost`, ce qui suffit pour un lancement local.
- **Fichiers statiques** : Django ne sert plus lui-même les fichiers CSS et les images. En production, cette tâche revient à un serveur web dédié. Pour tester en local sans serveur web, l'option `--insecure` force Django à les servir malgré tout :

```
python manage.py runserver --insecure
```

Cette option est réservée au test local : elle ne convient pas à un déploiement réel.

Avec `DEBUG=False`, les erreurs n'affichent plus le détail technique de Django mais une page d'erreur générique, ce qui évite d'exposer le code et la configuration.

## 6. Fonctionnalités

### Pages du socle

| Adresse | Page | Accès |
|---|---|---|
| `/` | Accueil : présentation du service, quelques livres mis en avant, liens vers l'inscription et la connexion | Tout le monde |
| `/inscription/` | Création d'un compte adhérent, avec numéro d'adhérent facultatif | Tout le monde |
| `/connexion/` | Connexion par adresse e-mail et mot de passe | Tout le monde |
| `/deconnexion/` | Déconnexion (requête POST, depuis le bouton de la barre de navigation) | Personne connectée |
| `/catalogue/` | Liste des livres, avec recherche par titre, auteur ou année de parution, et filtre par genre | Tout le monde |
| `/catalogue/<id>/` | Détail d'un livre ; le bouton « Réserver » n'apparaît que pour une personne connectée | Tout le monde |
| `/catalogue/<id>/demande/` | Confirmation d'une réservation, sans champ à remplir | Adhérent connecté |
| `/mes-demandes/` | Liste des réservations de l'adhérent avec leur état, et bouton d'annulation pour celles qui sont en attente | Adhérent connecté |
| `/gestion/` | Liste de toutes les réservations, les plus récentes en premier, avec un bouton par changement d'état possible | Bibliothécaire |
| `/admin/` | Interface d'administration de Django, où tous les modèles sont consultables | Superutilisateur, à créer lors de l'installation (section 3) |

### Contrôle d'accès

Les protections sont faites côté serveur, et pas seulement en masquant des liens :

- un visiteur anonyme qui tente d'accéder à une page réservée est redirigé vers la page de connexion ;
- un adhérent qui tente d'accéder à l'espace de gestion reçoit une erreur 403 ;
- un adhérent ne peut agir que sur ses propres réservations.

### Interface

Toutes les pages héritent d'un gabarit de base commun. La barre de navigation s'adapte au visiteur : anonyme, adhérent ou bibliothécaire. Chaque action donne lieu à un message de confirmation ou d'erreur, et les erreurs de formulaire sont affichées à côté des champs concernés.

### Fonctionnalités bonus

- **Bonus du thème** : la page de détail d'un livre affiche le nombre d'exemplaires encore disponibles, c'est-à-dire le nombre d'exemplaires moins le nombre de réservations actives.

Les autres fonctionnalités bonus du brief n'ont pas été réalisées : le temps disponible a été consacré au socle.


## 7. Modèle de données

Le modèle conceptuel (MCD) et le modèle logique (MLD) réalisés au cadrage du projet se trouvent dans le dossier `docs/` : [`MCD.png`](docs/MCD.png) et [`MLD.png`](docs/MLD.png). Ils représentent la modélisation initiale ; les tableaux ci-dessous décrivent les modèles tels qu'ils sont codés.

### Relations

```
 Genre  1 ───── 0..n  Livre  1 ───── 0..n  Reservation  0..n ───── 1  Emprunteur
```

- Un livre appartient à un seul genre ; un genre regroupe plusieurs livres.
- Une réservation concerne un seul livre et un seul emprunteur ; un livre et un emprunteur peuvent avoir plusieurs réservations.
- Toutes les clés étrangères sont en `on_delete=PROTECT` : un genre qui contient des livres, un livre ou un compte qui a des réservations ne peut pas être supprimé, ce qui préserve l'historique des réservations.

### Emprunteur (application `users`)

Modèle utilisateur personnalisé, hérité d'`AbstractUser` et déclaré comme `AUTH_USER_MODEL`. L'adresse e-mail remplace le nom d'utilisateur comme identifiant de connexion.

| Champ | Type | Contraintes |
|---|---|---|
| `email` | Adresse e-mail | Unique, identifiant de connexion |
| `prenom` | Texte (150) | Obligatoire |
| `nom` | Texte (150) | Obligatoire |
| `password` | Texte | Mot de passe haché par Django |
| `role` | Texte (50) | `adhérent` ou `gestionnaire` |
| `numero_adherent` | Texte (8) | Unique |

Le modèle hérite aussi des champs d'authentification de Django (`is_staff`, `is_superuser`, `is_active`, `last_login`, `date_joined`).

### Genre (application `catalogue`)

| Champ | Type | Contraintes |
|---|---|---|
| `nom` | Texte (50) | Unique |

### Livre (application `catalogue`)

| Champ | Type | Contraintes |
|---|---|---|
| `titre` | Texte (200) | Obligatoire |
| `auteur` | Texte (100) | Obligatoire |
| `annee` | Entier | Entre 1850 et 2025 |
| `resume` | Texte long | Obligatoire |
| `exemplaires` | Entier | Entre 1 et 4 |
| `isbn` | Texte (13) | Unique |
| `genre` | Clé étrangère vers Genre | Colonne `categorie_id`, comme dans le fichier CSV |

### Reservation (application `reservation`)

| Champ | Type | Contraintes |
|---|---|---|
| `emprunteur` | Clé étrangère vers Emprunteur | Obligatoire |
| `livre` | Clé étrangère vers Livre | Obligatoire |
| `etat` | Texte (20) | Un des états ci-dessous, `En attente` à la création |
| `date_creation` | Date | Date du jour par défaut, conservée depuis le CSV au chargement |
| `date_modification` | Date | Date du jour par défaut, conservée depuis le CSV au chargement |

### États d'une réservation

```
                    ┌──────────► Acceptée
                    │
  En attente ───────┼──────────► Refusée
                    │
                    └──────────► Annulée
```

Une réservation est créée à l'état « En attente ». Les trois autres états sont définitifs : aucune transition n'en part. Toute transition absente de ce schéma est refusée par la méthode `changer_etat` du modèle.

| Transition | Déclenchée par |
|---|---|
| En attente → Acceptée | Bibliothécaire, depuis `/gestion/` |
| En attente → Refusée | Bibliothécaire, depuis `/gestion/` |
| En attente → Annulée | Adhérent, depuis `/mes-demandes/` |

Ces états diffèrent de ceux de la fiche du thème (en attente, prête, empruntée, rendue, annulée) : le cycle de prêt complet n'a pas été implémenté.

## 8. Règles métier et vérification

### Règle métier

Une réservation est refusée dans deux cas :

- le livre a déjà autant de réservations actives que d'exemplaires ;
- l'adhérent a déjà trois réservations actives.

Une réservation est dite active lorsqu'elle est à l'état « En attente » ou « Acceptée ».

La règle est vérifiée côté serveur au moment du dépôt de la réservation, dans [fichier et fonction ou vue concernés]. Si elle n'est pas respectée, la réservation n'est pas créée et l'adhérent voit un message qui explique pourquoi.

### Cas limites présents dans les données

Les données fournies contiennent des situations qui permettent de vérifier la règle :

| Cas | Compte ou livre concerné | Résultat attendu |
|---|---|---|
| Livre dont tous les exemplaires sont réservés | [titre du livre] | La réservation est refusée avec un message |
| Adhérent qui a déjà trois réservations actives | [e-mail] | La réservation est refusée avec un message |
| [autre cas] | [compte ou livre] | [résultat] |

### Scénario de vérification

Le scénario de vérification se trouve dans [`docs/scenario_verification.md`](docs/scenario_verification.md). Il parcourt l'application de l'inscription jusqu'au traitement d'une réservation par un bibliothécaire, et couvre la règle métier, le contrôle d'accès, les formulaires invalides et le chargement des données.

<!-- ### Tests automatiques

Le projet contient des tests automatiques, à lancer depuis le dossier `Bibliothèque_de_Quartier/` :

```
python manage.py test
``` -->

Django crée une base de test temporaire, exécute les tests puis la supprime : la base de données du projet n'est pas modifiée.

## 9. Choix techniques

### Découpage en applications

Le projet est découpé en trois applications : `users` pour les comptes, `catalogue` pour les genres et les livres, `reservation` pour les réservations. Chaque application correspond à un domaine distinct du brief, ce qui a permis à chaque membre du groupe d'en prendre une en charge sans conflit sur les mêmes fichiers.

### Rôle et information propre au compte

Les comptes reposent sur un modèle utilisateur personnalisé, `Emprunteur`, hérité d'`AbstractUser`, qui porte directement le rôle (`adhérent` ou `gestionnaire`) et le numéro d'adhérent. Un modèle personnalisé était nécessaire pour faire de l'adresse e-mail l'identifiant de connexion, comme l'exigent les comptes de démonstration ; il a été créé dès la modélisation, en même temps que les autres modèles, car Django déconseille de changer de modèle utilisateur après la première migration. Pour distinguer les bibliothécaires des adhérents, les vues s'appuient sur ce champ `role` et sur l'attribut `is_staff` fourni par Django.

### Blocage des transitions interdites

Les transitions autorisées sont définies dans une seule méthode du modèle, `Reservation.changer_etat`, qui lève une erreur pour toute transition absente de la liste. La règle étant dans le modèle et non dans les templates, une transition interdite est refusée même si quelqu'un forge l'adresse du bouton à la main. [Comment les vues réservent chaque transition à son rôle : à compléter.]

<!-- ### Protection des pages

[Mécanisme utilisé pour rediriger un visiteur anonyme vers la connexion et renvoyer une erreur 403 à un adhérent sur l'espace de gestion : décorateurs, mixins, vérification dans la vue… À compléter, avec la justification.] -->

### Type de vues

Les vues sont des vues basées sur des classes. Ce choix a été fait à la demande du formateur, pour aller au-delà des vues fonction du tutoriel. Les vues génériques de Django (liste, détail, formulaire) évitent de réécrire la même logique pour chaque page, et le contrôle d'accès s'ajoute par héritage plutôt que d'être répété dans chaque vue.

### Commande de chargement

La commande `charger_donnees` s'appuie sur la bibliothèque django-import-export, qui fait correspondre les colonnes des fichiers CSV aux champs des modèles. Chaque ligne est identifiée par la colonne `id` du fichier, qui est conservée en base : une relance met à jour les lignes existantes au lieu de créer des doublons, et les colonnes `utilisateur_id`, `objet_id` et `categorie_id` désignent directement les bons enregistrements. Les mots de passe sont attribués après l'import, uniquement aux comptes qui n'en ont pas encore, pour qu'une relance ne réinitialise pas un mot de passe déjà modifié.

### Conservation des dates

Les dates des réservations utilisent une valeur par défaut (`default=date.today`) plutôt que `auto_now` ou `auto_now_add`, qui écraseraient les dates du fichier par la date du chargement. Ces champs sont des dates sans heure, ce qui évite la question des dates naïves et conscientes du fuseau horaire.

### Suppressions protégées

Toutes les clés étrangères sont en `on_delete=PROTECT`. Supprimer un livre, un genre ou un compte effacerait sinon en cascade les réservations associées, et donc l'historique de la bibliothèque.

### Configuration

La clé secrète, le mode débogage, le nom de la base et le mot de passe des comptes de démonstration sont lus dans le fichier `.env`, exclu du dépôt. Aucune valeur sensible n'est écrite dans le code. Les données CSV ne sont pas non plus versionnées, conformément à la consigne des formateurs.

### Écarts avec le brief

- **Mise en forme** : le CSS est écrit à la main, sans Tailwind CSS. L'équipe compte deux développeurs débutants, et le temps disponible a été donné en priorité à un socle complet et fonctionnel plutôt qu'à l'apprentissage d'un framework CSS.
- **États des réservations** : le cycle de prêt de la fiche du thème (prête, empruntée, rendue) n'a pas été implémenté ; les états réellement utilisés sont décrits dans la section 7.
- **Schémas** : les fichiers de `docs/` représentent la modélisation initiale et n'ont pas été mis à jour au fil du développement ; la section 7 décrit les modèles tels qu'ils sont codés.

## 10. Structure du projet

Les dossiers `__pycache__/` et les fichiers de migration ne sont pas détaillés. Les éléments marqués « non versionné » sont créés localement lors de l'installation.

```
.
├── .env.example                  Modèle du fichier de configuration
├── .gitignore
├── README.md
├── requirements.txt              Dépendances Python
├── docs/
│   ├── MCD.png                   Modèle conceptuel de données
│   ├── MLD.png                   Modèle logique de données
│   └── scenario_verification.md  Scénario de vérification
└── Bibliothèque_de_Quartier/     Projet Django
    ├── manage.py
    ├── .env                      Configuration locale (non versionné)
    ├── db.sqlite3                Base de données (non versionné)
    ├── Bibliothèque_de_Quartier/ Configuration du projet
    │   ├── settings.py
    │   ├── urls.py               Routes principales
    │   ├── resources.py          Correspondance entre colonnes CSV et modèles, pour le chargement
    │   ├── asgi.py
    │   └── wsgi.py
    ├── donnees/                  Fichiers CSV du brief, à copier (non versionnés)
    ├── templates/                Gabarits communs
    │   ├── base.html             Gabarit de base dont héritent toutes les pages
    │   ├── accueil.html          Page d'accueil
    │   └── includes/
    │       ├── header.html       Barre de navigation
    │       └── footer.html
    ├── static/
    │   └── css/style.css         Feuille de style commune
    ├── users/                    Comptes : modèle Emprunteur, inscription, connexion
    │   ├── models.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   ├── tests.py
    │   ├── forms/
    │   │   └── inscriptionForm.py
    │   ├── management/commands/
    │   │   └── charger_donnees.py   Commande de chargement des données
    │   ├── migrations/
    │   ├── static/users/css/style.css
    │   └── templates/users/
    │       ├── base.html
    │       ├── index.html
    │       ├── liste_users.html
    │       └── auth/
    │           ├── inscription.html
    │           └── login.html
    ├── catalogue/                Catalogue : genres et livres
    │   ├── models/
    │   │   ├── genre.py
    │   │   └── livre.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   ├── tests.py
    │   ├── migrations/
    │   ├── static/catalogue/css/style.css
    │   └── templates/catalogue/
    │       ├── liste_livres.html
    │       └── detail_livre.html
    └── reservation/              Réservations : dépôt, suivi et gestion
        ├── models.py
        ├── views.py
        ├── urls.py
        ├── admin.py
        ├── tests.py
        ├── migrations/
        └── templates/reservation/
            ├── livres_a_reserver.html
            ├── liste_reservations.html
            └── gestion_reservations.html
```

Les modèles du catalogue sont répartis dans un paquet `models/`, un fichier par modèle, et le formulaire d'inscription dans un paquet `forms/`. Chaque application range ses templates et ses fichiers statiques dans un sous-dossier à son nom, pour éviter les collisions entre applications.


## 11. Organisation du travail

### Répartition

La modélisation de la base de données a été faite en commun, au cadrage du projet. Chaque membre a ensuite pris en charge une application (`users`, `catalogue`, `reservation`), ainsi qu'une tâche transversale : la commande de chargement, la mise en forme CSS ou la présentation finale. Le détail figure dans la section 1.

La répartition a été décidée en réunion d'équipe. Aucun tableau Kanban n'a été tenu : le suivi de l'avancement s'est fait au fil des pull requests.

### Workflow Git

- Les branches `main` et `develop` sont protégées : personne ne peut y pousser directement.
- Chaque fonctionnalité est développée sur sa propre branche.
- Une branche de fonctionnalité est intégrée par une pull request, qui doit être approuvée par un autre membre du groupe avant d'être fusionnée.
- La branche `main` est alimentée uniquement par une pull request depuis `develop`, puis fusionnée : elle ne reçoit que du code déjà intégré et vérifié sur `develop`.

### Difficultés rencontrées

La principale difficulté a été la mise en commun du code. Chaque application ayant été développée séparément, certaines parties ont dû être réadaptées d'un côté ou de l'autre pour fonctionner ensemble.

Avec le recul, fixer dès le cadrage des conventions communes (noms des champs, valeurs des états et des rôles, noms des URL) aurait réduit ce travail d'intégration.

                                                            Mauro
