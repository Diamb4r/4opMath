# Application educative Flask

Application web Flask pour gerer des cours, lecons, modules pedagogiques et quiz de mathematiques.

## Fichiers importants

- `run.py` : point d'entree de l'application.
- `app/` : code Flask, modeles, formulaires, vues, templates et contenu pedagogique.
- `app/content/` : cours, formules, exemples et quiz.
- `instance/app.db` : base SQLite locale.
- `migrations/` : migrations Flask-Migrate/Alembic.
- `requirements.txt` : dependances Python.
- `.venv/` : environnement local de developpement, ignore par Git.

## Lancer l'application

```powershell
.venv\Scripts\python.exe run.py
```

Mode production local avec Waitress :

```powershell
.venv\Scripts\python.exe serve.py
```

Si l'environnement virtuel doit etre recree :

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Comptes locaux

Les mots de passe temporaires peuvent etre changes depuis `Mot de passe` apres connexion.

- `Diambar` : eleve
- `Fall` : professeur
- `demba` : professeur
- `admin` : administrateur local

Mot de passe temporaire actuel : `Temp1234!`

## Fonctionnalites

- Navigation commune sur toutes les pages.
- Cours et lecons dans la base SQLite.
- Import des contenus `app/content/mathematiques` vers les cours de la base.
- Modules et chapitres de mathematiques lus depuis les fichiers.
- Quiz interactifs avec suivi des tentatives.
- Espace professeur pour importer les contenus et modifier les quiz avec un formulaire.
- Administration des utilisateurs : creation de comptes professeur/admin, changement de role, suppression.
- Suppression de cours et de lecons pour les comptes professeur/admin.
- Page profil, changement de mot de passe, progression et erreurs 403/404.

## Organisation des donnees

Les contenus de mathematiques dans `app/content/mathematiques` sont la source principale pour les modules, chapitres et quiz interactifs.
La base SQLite sert aux comptes, aux cours/lecons crees par les professeurs, aux imports depuis les fichiers et au suivi des resultats.

## Preparation production

1. Copier `.env.example` en `.env`.
2. Remplacer `SECRET_KEY` par une valeur longue et secrete.
3. Mettre `DEBUG=False`.
4. Utiliser une base durable via `DATABASE_URL`.
5. Lancer l'application derriere un serveur WSGI adapte a Windows, par exemple Waitress.

## Sauvegarde SQLite

```powershell
.venv\Scripts\python.exe scripts\backup_sqlite.py
```

Les sauvegardes sont creees dans `backups/`, ignore par Git.

## Copie hors OneDrive

Pour eviter les fichiers verrouilles par OneDrive, une copie de travail peut etre placee dans `C:\Projets\4op`.

## Travail restant avant hebergement public

- Remplacer les comptes et mots de passe temporaires.
- Tester le parcours avec de vrais eleves.
- Choisir une base de donnees de production.
- Configurer un serveur WSGI et une sauvegarde de base.

## Git

Le fichier `.gitignore` exclut les environnements virtuels, caches, logs, base locale et uploads generes.
