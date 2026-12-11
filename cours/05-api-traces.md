# 05 — API des traces et cache Redis

## Objectif

Exposer les traces paginées, avec cache.

## Contrat

`GET /api/traces?page=1&size=20`, triées de la plus récente à la plus ancienne.

```json
{
  "items": [
    {
      "id": 123,
      "name": "Sortie du matin",
      "sportType": "Ride",
      "distanceM": 42000.0,
      "movingTimeS": 5400,
      "elevationGainM": 650.0,
      "startDate": "2026-11-30T08:12:00Z",
      "polyline": "..."
    }
  ],
  "page": 1,
  "size": 20,
  "total": 134
}
```

## Étapes

- [x] Valider `page` et `size` (bornes, 400 si invalide).
- [x] Filtrer sur l'athlète de la session, jamais sur un paramètre de la requête.
- [x] Paginer avec `db.paginate`.
- [x] Sérialiser. Au choix : à la main, ou essayer Pydantic (souvent demandé en Python).
- [x] Mettre en cache dans Redis, durée de vie 5 min.
- [x] Invalider à chaque import. Piste : un numéro de version par athlète inclus dans la clé.
- [x] Si Redis tombe, l'endpoint doit continuer à répondre depuis Postgres.
- [x] Tests : 401 sans session, isolation entre deux athlètes, pagination, invalidation.

## Terminé quand

- [x] Au deuxième appel, la réponse vient de Redis (`redis-cli monitor` pour le voir).
- [x] Un import rafraîchit la liste immédiatement.

## Références

- [redis-py](https://redis.readthedocs.io/)
- [Pagination Flask-SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/en/stable/pagination/)
- [Pydantic](https://docs.pydantic.dev/)
