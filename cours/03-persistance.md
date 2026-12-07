# 03 — PostgreSQL et migrations

## Objectif

Modèles SQLAlchemy et schéma versionné.

## Repères

| Java | Python |
|---|---|
| JPA / Hibernate | SQLAlchemy 2 |
| Flyway | Alembic (via Flask-Migrate) |
| JDBC driver | `psycopg` 3 |
| `@Transactional` | `db.session.commit()` / `rollback()` |

## Étapes

- [x] Écrire `compose.yaml` à la racine avec :
  - `postgres:17-alpine` exposé sur le port **5433**, avec volume et healthcheck
  - `redis:8-alpine` exposé sur le port 6379
- [x] Ajouter les dépendances.

```bash
uv add flask-sqlalchemy flask-migrate "psycopg[binary]" redis
```

- [x] `DATABASE_URL` au format `postgresql+psycopg://user:password@localhost:5433/traces`.
- [x] Créer `app/extensions.py` (`db`, `migrate`) et les initialiser dans la factory.
- [x] Créer `app/models.py` :

**athlete**

| colonne | type |
|---|---|
| `id` | BIGINT, PK (id Strava) |
| `firstname` | TEXT |
| `access_token`, `refresh_token` | TEXT |
| `expires_at` | TIMESTAMPTZ |

**trace**

| colonne | type |
|---|---|
| `id` | BIGINT, PK (id d'activité Strava) |
| `athlete_id` | BIGINT, FK |
| `name`, `sport_type` | TEXT |
| `distance_m`, `elevation_gain_m` | DOUBLE PRECISION |
| `moving_time_s` | INTEGER |
| `start_date` | TIMESTAMPTZ |
| `polyline` | TEXT, nullable |

Index sur `(athlete_id, start_date DESC)`.

- [x] Initialiser et générer la première migration (depuis `backend/`) : `flask db init`, `flask db migrate`, `flask db upgrade`, préfixés par `uv run flask --app app`.
- [x] **Relire** le fichier généré : l'autogénération n'est pas infaillible.
- [ ] Ajouter `GET /api/ready` : `200` si Postgres et Redis répondent, `503` sinon.
- [ ] Tests : prévoir une base dédiée `traces_test`.

## Terminé quand

- [ ] Les tables existent (`docker compose exec postgres psql -U <user> -d traces -c '\dt'`).
- [ ] `/api/ready` renvoie 503 quand tu arrêtes Redis.

## Références

- [Flask-SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/)
- [SQLAlchemy 2 ORM Quickstart](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [Flask-Migrate](https://flask-migrate.readthedocs.io/)
