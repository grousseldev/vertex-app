# 02 — Flask : les bases

## Objectif

Une API Flask structurée, configurable et testée.

## Repères Spring → Flask

| Spring Boot | Flask |
|---|---|
| `@SpringBootApplication` | application factory `create_app()` |
| `@RestController` + `@RequestMapping` | `Blueprint` + `url_prefix` |
| `application.yml` | `app.config` + variables d'environnement |
| `@ControllerAdvice` | `@app.errorhandler` |
| Injection de dépendances | extensions, `current_app`, `g`, simples paramètres |
| Tomcat embarqué | serveur WSGI externe (Gunicorn) |
| Maven | `uv` + `pyproject.toml` |

## À chercher

Application factory, contexte d'application et de requête, décorateurs Python, blueprints, fixtures pytest.

## Étapes

- [x] Initialiser le projet.

```bash
uv init --bare --python 3.13 backend
```

- [x] Depuis `backend/`, ajouter les dépendances.

```bash
uv add flask python-dotenv gunicorn requests
```

```bash
uv add --dev pytest ruff
```

- [x] Créer cette structure :

```
backend/
├── app/
│   ├── __init__.py     create_app()
│   ├── config.py       lecture des variables d'environnement
│   └── health.py       blueprint
├── tests/
│   ├── conftest.py     fixtures app et client
│   └── test_health.py
├── .env
└── .env.example
```

- [x] `GET /api/health` → `200 {"status": "ok"}`.
- [x] `create_app()` accepte une config de surcharge (pour les tests).
- [x] Faire échouer le démarrage si `SECRET_KEY` est absente.
- [x] Renvoyer les erreurs 404 et 500 en JSON, pas en HTML.
- [x] Écrire le test du endpoint de santé avec `app.test_client()`.
- [ ] Configurer `ruff` dans `pyproject.toml`.
- [x] Si `uv run pytest` ne trouve pas le module `app` : regarder l'option `pythonpath` de pytest.

## Lancer

Port **5001** : sur macOS le 5000 est pris par AirPlay.

```bash
uv run flask --app app run --debug --port 5001
```

## Terminé quand

- [x] `curl localhost:5001/api/health` répond.
- [x] `uv run pytest` et `uv run ruff check` passent.

## Références

- [Tutoriel Flask](https://flask.palletsprojects.com/en/stable/tutorial/)
- [Application factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)
- [Tester une app Flask](https://flask.palletsprojects.com/en/stable/testing/)
