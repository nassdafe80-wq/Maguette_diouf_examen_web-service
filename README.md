# API Bibliothèque — Django REST Framework

## Installation rapide

```bash
# 1. Environnement virtuel
python -m venv env_bibliotheque
source env_bibliotheque/bin/activate   # Linux/Mac
# env_bibliotheque\Scripts\activate   # Windows

# 2. Dépendances
pip install -r requirements.txt

# 3. Base de données
python manage.py makemigrations
python manage.py migrate

# 4. Superutilisateur
python manage.py createsuperuser

# 5. Lancer le serveur
python manage.py runserver
```

## Endpoints disponibles

| URL | Méthode | Description |
|-----|---------|-------------|
| `/api/` | GET | Liste des endpoints (Browsable API) |
| `/api/docs/` | GET | Documentation Swagger interactive |
| `/api/auth/token/` | POST | Obtenir un token JWT |
| `/api/auth/token/refresh/` | POST | Rafraîchir le token |
| `/api/auteurs/` | GET/POST | Liste / créer auteur |
| `/api/auteurs/{id}/` | GET/PUT/PATCH/DELETE | Détail auteur |
| `/api/auteurs/{id}/livres/` | GET | Livres d'un auteur |
| `/api/auteurs/stats/` | GET | Statistiques globales |
| `/api/livres/` | GET/POST | Liste / créer livre |
| `/api/livres/{id}/` | GET/PUT/PATCH/DELETE | Détail livre |
| `/api/livres/disponibles/` | GET | Livres disponibles |
| `/api/livres/{id}/emprunter/` | POST | Emprunter un livre |
| `/api/livres/{id}/rendre/` | POST | Rendre un livre |
| `/api/tags/` | GET/POST | Liste / créer tag |
| `/api/emprunts/` | GET/POST | Mes emprunts |
| `/api/emprunts/{id}/retourner/` | POST | Retourner un emprunt |
| `/api/profil/` | GET/PUT | Mon profil lecteur |
| `/admin/` | - | Interface d'administration |

## Filtres disponibles sur /api/livres/

```
?categorie=roman
?annee_min=1900&annee_max=1950
?titre=misérables
?auteur_nom=hugo
?disponible=true
?search=hugo         ← recherche fulltext
?ordering=titre      ← tri croissant
?ordering=-annee_publication  ← tri décroissant
?page=2&size=5       ← pagination
```

## Authentification JWT

```bash
# Obtenir un token
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"username": "admin", "password": "monpassword"}'

# Utiliser le token
curl http://127.0.0.1:8000/api/livres/ \
  -H 'Authorization: Bearer <votre_token>'
```

## Tests

```bash
python manage.py test api
```
