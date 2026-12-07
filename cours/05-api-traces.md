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

- [ ] Valider `page` et `size` (bornes, 400 si invalide).
- [ ] Filtrer sur l'athlète de la session, jamais sur un paramètre de la requête.
- [ ] Paginer avec `db.paginate`.
- [ ] Sérialiser. Au choix : à la main, ou essayer Pydantic (souvent demandé en Python).
- [ ] Mettre en cache dans Redis, durée de vie 5 min.
- [ ] Invalider à chaque import. Piste : un numéro de version par athlète inclus dans la clé.
- [ ] Si Redis tombe, l'endpoint doit continuer à répondre depuis Postgres.
- [ ] Tests : 401 sans session, isolation entre deux athlètes, pagination, invalidation.

## Terminé quand

- [ ] Au deuxième appel, la réponse vient de Redis (`redis-cli monitor` pour le voir).
- [ ] Un import rafraîchit la liste immédiatement.

## Références

- [redis-py](https://redis.readthedocs.io/)
- [Pagination Flask-SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/en/stable/pagination/)
- [Pydantic](https://docs.pydantic.dev/)
