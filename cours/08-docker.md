# 08 — Docker

## Objectif

Deux images et la stack complète lancée par Compose.

## Étapes

- [ ] `backend/Dockerfile` : installation avec `uv` (`uv sync --frozen --no-dev`), multi-stage, utilisateur non root, Gunicorn sur le port 8000 avec `"app:create_app()"`.
- [ ] Augmenter le timeout Gunicorn : le premier import peut dépasser les 30 s par défaut.
- [ ] `frontend/Dockerfile` : build Node 24, puis `nginxinc/nginx-unprivileged:alpine` (port 8080).
- [ ] `frontend/nginx.conf` :

```nginx
server {
  listen 8080;
  root /usr/share/nginx/html;

  location /api/ {
    proxy_pass http://api:8000;
  }

  location / {
    try_files $uri /index.html;
  }
}
```

- [ ] Un `.dockerignore` par image (`.env`, `.venv`, `node_modules`, `dist`).
- [ ] Compléter `compose.yaml` :
  - `migrate` : image backend, exécute `flask db upgrade` puis s'arrête
  - `api` : démarre après `migrate`
  - `web` : publié sur `8080`
- [ ] Mettre les services applicatifs dans un `profile` Compose, pour garder le mode dev (bases seules).
- [ ] `PUBLIC_URL=http://localhost:8080`.
- [ ] Vérifier qu'aucun secret n'est dans les images (`docker history`).

## Terminé quand

- [ ] `http://localhost:8080` fonctionne de bout en bout.

## Références

- [uv avec Docker](https://docs.astral.sh/uv/guides/integration/docker/)
- [Déployer Flask avec Gunicorn](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/)
