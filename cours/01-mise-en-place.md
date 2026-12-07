# 01 — Mise en place

## Objectif

Outils installés, dépôt initialisé, accès Strava (réel ou simulé) décidé.

## Étapes

### Outils (Mac Apple Silicon)

- [ ] Installer ce qui manque. Docker, Node 24, kubectl, AWS CLI et gh sont déjà présents sur ta machine.

```bash
brew install uv k3d terramate hashicorp/tap/terraform
```

```bash
brew install --cask session-manager-plugin
```

- [ ] Ne pas utiliser le Python système (3.9) : `uv` gère la version.

```bash
uv python install 3.13
```

### Dépôt

- [ ] `git init` à la racine de `vertex-app`.
- [ ] Créer un `.gitignore` : `.env`, `*.env` (sauf `*.example`), `.venv/`, `node_modules/`, `dist/`, `.terraform/`, `*.tfstate*`.
- [ ] Créer le dépôt GitHub. Public conseillé : minutes Actions et images GHCR gratuites.
- [ ] Vérifier qu'aucun secret n'est suivi avant le premier push (`git status`).

### Strava : choisir une voie

**A. Avec abonnement Strava (API réelle)**

- [ ] Créer une application sur <https://www.strava.com/settings/api>.
- [ ] « Authorization Callback Domain » : `localhost`.
- [ ] Noter `Client ID` et `Client Secret` dans `backend/.env` (jamais dans Git).

Une nouvelle app est limitée à un seul athlète (toi), ce qui suffit ici.

**B. Sans abonnement (mode simulé)**

- [ ] Rien à créer. En leçon 04 tu écriras un faux client Strava activé par `STRAVA_FAKE=1`.

Tu peux commencer en B et passer en A plus tard : seul le client change.

## Terminé quand

- [ ] `uv --version`, `k3d version`, `terraform version`, `terramate version` répondent.
- [ ] Premier commit poussé, sans secret.

## Références

- [Prise en main de l'API Strava](https://developers.strava.com/docs/getting-started/)
- [Annonce du programme développeur 2026](https://communityhub.strava.com/insider-journal-9/an-update-to-our-developer-program-13428)
- [Documentation uv](https://docs.astral.sh/uv/)
