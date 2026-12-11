# 01 — Mise en place

## Objectif

Outils installés, dépôt initialisé, accès Strava (réel ou simulé) décidé.

## Étapes

### Outils (Mac Apple Silicon)

- [X] Installer ce qui manque. Docker, Node 24, kubectl, AWS CLI et gh sont déjà présents sur ta machine.

```bash
brew install uv k3d terramate hashicorp/tap/terraform
```

```bash
brew install --cask session-manager-plugin
```

- [X] Ne pas utiliser le Python système (3.9) : `uv` gère la version.

```bash
uv python install 3.13
```

### Dépôt

- [X] `git init` à la racine de `vertex-app`.
- [X] Créer un `.gitignore` : `.env`, `*.env` (sauf `*.example`), `.venv/`, `node_modules/`, `dist/`, `.terraform/`, `*.tfstate*`.
- [X] Créer le dépôt GitHub. Public conseillé : minutes Actions et images GHCR gratuites.
- [X] Vérifier qu'aucun secret n'est suivi avant le premier push (`git status`).

### Strava : choisir une voie

**A. Avec abonnement Strava (API réelle)**

- [X] Créer une application sur <https://www.strava.com/settings/api>.
- [X] « Authorization Callback Domain » : `localhost`.
- [X] Noter `Client ID` et `Client Secret` dans `backend/.env` (jamais dans Git).

Une nouvelle app est limitée à un seul athlète (toi), ce qui suffit ici.

## Terminé quand

- [X] `uv --version`, `k3d version`, `terraform version`, `terramate version` répondent.
- [X] Premier commit poussé, sans secret.

## Références

- [Prise en main de l'API Strava](https://developers.strava.com/docs/getting-started/)
- [Annonce du programme développeur 2026](https://communityhub.strava.com/insider-journal-9/an-update-to-our-developer-program-13428)
- [Documentation uv](https://docs.astral.sh/uv/)
