# 04 — Strava : OAuth et import

## Objectif

Se connecter avec Strava et importer ses activités en base.

## Contrat

| Route | Effet |
|---|---|
| `GET /api/auth/strava/login` | 302 vers Strava |
| `GET /api/auth/strava/callback` | échange le code, ouvre la session, 302 vers `/` |
| `POST /api/auth/logout` | 204 |
| `GET /api/me` | `{athleteId, firstname}` ou 401 |
| `POST /api/traces/sync` | `{imported: n}` |

Pas de Keycloak ici : la session Flask (cookie signé) contient l'id de l'athlète.

## Strava en bref

| Quoi | Où |
|---|---|
| Autorisation | `https://www.strava.com/oauth/authorize` (scope `activity:read_all`) |
| Jetons | `POST https://www.strava.com/oauth/token` |
| Activités | `GET https://www.strava.com/api/v3/athlete/activities?page=&per_page=&after=` |

- L'access token expire au bout de 6 h.
- Chaque rafraîchissement renvoie un **nouveau** refresh token : l'enregistrer.
- Limites en lecture : 200 requêtes / 15 min, 2 000 / jour.
- Le tracé est dans `map.summary_polyline` (format « encoded polyline »).
- L'URL de base de l'API doit changer en 2027 : la mettre en configuration et surveiller le [changelog](https://developers.strava.com/docs/changelog/).

## Configuration

`STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET`, `STRAVA_API_BASE_URL`, `STRAVA_FAKE`, `REDIS_URL`, `PUBLIC_URL` (`http://localhost:5173` en dev, le front Vite).

`redirect_uri` = `${PUBLIC_URL}/api/auth/strava/callback`.

## Étapes

### Client

- [x] `app/strava/client.py` : `exchange_code`, `refresh`, `list_activities`.
- [x] Mettre un `timeout` sur chaque appel (`requests` n'en a pas par défaut).
- [x] `app/strava/fake.py` : même interface, données en dur.
  - Générer des tracés avec le paquet `polyline` (`uv add --dev polyline`, puis `polyline.encode([(45.19, 5.72), ...])`) et coller les chaînes obtenues.
  - Prévoir une cinquantaine d'activités, dont quelques-unes sans tracé.
- [x] Choisir le client dans la factory selon `STRAVA_FAKE`. En mode simulé, `/login` ouvre directement une session.

### OAuth

- [x] `/login` : générer un `state` aléatoire, le stocker dans Redis avec une durée de vie de 10 min.
- [x] `/callback` : consommer le `state` (usage unique), refuser sinon.
- [x] Vérifier que le scope accordé contient bien `activity:read_all`.
- [x] Créer ou mettre à jour l'athlète, remplir la session.
- [x] Cookie de session : `HttpOnly`, `SameSite=Lax`, `Secure` piloté par configuration.
- [x] Écrire un décorateur `@login_required`.

### Import

- [x] Rafraîchir le jeton s'il expire dans moins de 5 min.
- [x] Paginer jusqu'à obtenir une page vide.
- [x] Upsert Postgres (`insert(...).on_conflict_do_update`) : relancer l'import ne crée pas de doublon.
- [x] Import incrémental avec `after` = date de la dernière trace connue.
- [x] Verrou Redis (`SET NX EX`) : un seul import à la fois par athlète (409 sinon).
- [x] Gérer 401 (reconnexion) et 429 (quota) proprement.
- [x] Ne jamais journaliser les jetons.

### Tests

- [x] Tester le callback (state valide, invalide) et l'upsert avec le faux client.

## Tester à la main

Tant que le front n'existe pas, mettre `PUBLIC_URL=http://localhost:5001` et ouvrir `http://localhost:5001/api/auth/strava/login` dans le navigateur. La redirection finale vers `/` donnera une 404 : normal. Depuis la console du navigateur, sur cette même page, lancer l'import :

```js
await (await fetch('/api/traces/sync', { method: 'POST' })).json()
```

## Terminé quand

- [x] La table `trace` est remplie.
- [x] Deux imports successifs laissent le même nombre de lignes.

## Références

- [Authentification Strava](https://developers.strava.com/docs/authentication/)
- [Référence de l'API](https://developers.strava.com/docs/reference/)
- [Sessions Flask](https://flask.palletsprojects.com/en/stable/quickstart/#sessions)
