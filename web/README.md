# ESM — Backend API (Django + DRF)

Backend du réseau social ESTIM. Stack : Django 6, Django REST Framework, JWT,
Stream Chat (messagerie temps réel, images/vidéos/audio), Google Sign-In.

## Installation

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # remplir STREAM_API_KEY / STREAM_API_SECRET / GOOGLE_CLIENT_ID
python manage.py makemigrations accounts feeds stories timetable notifications
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Auth

Toutes les routes (sauf login/register/Google) exigent :
`Authorization: Bearer <access_token>`

| Méthode | Route | Description |
|---|---|---|
| POST | `/api/auth/register/` | inscription (username, email, password, first_name, last_name, filiere?, niveau?) |
| POST | `/api/auth/login/` | JWT + données utilisateur |
| POST | `/api/auth/google/` | `{"id_token": "..."}` → JWT (crée le compte si besoin) |
| POST | `/api/auth/token/refresh/` | rafraîchit l'access token (SimpleJWT) |
| GET/PATCH/DELETE | `/api/auth/me/` | profil, mise à jour (multipart), suppression de compte |
| POST | `/api/auth/change-password/` | changement de mot de passe |

## Utilisateurs

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/filieres/` | liste des filières |
| GET | `/api/users/search/?q=` | recherche |
| GET | `/api/users/<id>/` | profil public |
| POST/DELETE | `/api/users/<id>/follow/` | suivre / ne plus suivre |
| GET | `/api/users/<id>/followers/` · `/following/` | abonnés / abonnements |

## Feed (façon Threads)

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/feed/` | posts des abonnements + mes posts + reposts (paginé) |
| POST | `/api/posts/create/` | `multipart: text?, image?, parent?` (parent = réponse) |
| GET/DELETE | `/api/posts/<id>/` | détail / suppression (auteur) |
| GET | `/api/posts/<id>/replies/` | réponses |
| POST/DELETE | `/api/posts/<id>/like/` | aimer |
| POST/DELETE | `/api/posts/<id>/repost/` | republier |

## Stories (24 h + vues)

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/stories/` | stories actives groupées par auteur (moi + abonnements), `all_viewed` |
| POST | `/api/stories/create/` | `multipart: image, caption?` |
| GET/DELETE | `/api/stories/<id>/` | détail (+ liste des viewers si auteur) / suppression |
| POST | `/api/stories/<id>/view/` | marque comme vue |

## Emploi du temps

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/timetable/?filiere=GI&niveau=L1` | semaine (par défaut : la filière/niveau de l'utilisateur) |
| POST | `/api/timetable/` | créer un cours (**teacher/admin**) |
| GET/PATCH/DELETE | `/api/timetable/<id>/` | détail / modif / suppression (**teacher/admin**) |

## Chat — Stream Chat au complet

L'app mobile se connecte **directement** au SDK Stream (getstream.io) avec le
token fourni par le backend — envoi/réception instantanés, **images, vidéos,
audio, pièces jointes, indicateurs de frappe, accusés de lecture, push** sont
gérés nativement par Stream, sans WebSocket maison.

| Méthode | Route | Description |
|---|---|---|
| POST | `/api/chat/token/` | token Stream + sync du profil + auto-join canal filière |
| POST | `/api/chat/dm/` | `{"user_id": 42}` → conversation 1-1 (identifiant déterministe, sans doublon) |
| POST | `/api/chat/groups/` | `{"name", "member_ids": [...], "image"?}` → créer un groupe |
| GET | `/api/chat/channels/` | mes conversations triées par activité |
| POST | `/api/chat/filiere/` | rejoindre le canal de sa filière |

## Notifications

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/notifications/` | 100 dernières + `unread_count` |
| POST | `/api/notifications/<id>/read/` | marquer lue |
| POST | `/api/notifications/read-all/` | tout marquer lu |

Déclenchées automatiquement : follow, like, repost, reply.

## Côté mobile (Expo) — flux Google

1. `expo-auth-session` / `@react-native-google-signin` → récupérer `id_token`.
2. `POST /api/auth/google/` avec cet id_token → recevoir access/refresh JWT.
3. Les requêtes suivantes portent `Authorization: Bearer <access>`.
4. `POST /api/chat/token/` → token Stream → connexion du SDK Stream Chat.

## Admin

`python manage.py createsuperuser` puis `/admin/` : utilisateurs, filières,
posts, stories (+ vues), cours, notifications.

## Notes

- Pas d'interface web : uniquement une API REST (le front est React Native Expo).
- Les features IA (modération, suggestions) sont volontairement absentes.
- Stories expirées : filtrées à la lecture (`expires_at > now`), un cron de
  purge peut être ajouté plus tard.
