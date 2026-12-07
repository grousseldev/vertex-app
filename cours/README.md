# Cours : afficher ses traces Strava (Flask, React, Kubernetes, AWS)

Projet fil rouge inspiré de Vertex, réduit à : connexion Strava, import des activités, liste et carte.

## Leçons

| # | Leçon | Nouveau pour toi | Résultat |
|---|---|---|---|
| 01 | [Mise en place](01-mise-en-place.md) | | Outils, dépôt, app Strava |
| 02 | [Flask : les bases](02-flask-bases.md) | oui | API qui répond et testée |
| 03 | [PostgreSQL et migrations](03-persistance.md) | en partie | Schéma versionné |
| 04 | [Strava : OAuth et import](04-strava.md) | en partie | Activités en base |
| 05 | [API des traces et cache Redis](05-api-traces.md) | en partie | API complète |
| 06 | [React : la liste](06-react-liste.md) | oui | Liste paginée |
| 07 | [React : la carte](07-react-carte.md) | oui | Carte interactive |
| 08 | [Docker](08-docker.md) | | Stack complète en une commande |
| 09 | [Kubernetes : les bases](09-kubernetes-bases.md) | oui | Premier déploiement dans k3d |
| 10 | [Kubernetes : la stack](10-kubernetes-stack.md) | oui | **Jalon : app complète en local** |
| 11 | [Terraform et Terramate sur AWS](11-terraform-aws.md) | | *Plus tard.* Serveur k3s sur EC2 |
| 12 | [GitHub Actions](12-github-actions.md) | | *Plus tard.* CI et déploiement automatique |
| 13 | [Bonus et entretien](13-bonus-entretien.md) | | Approfondissements |

**Parcours actuel : 01 → 10, puis 13.** Le déploiement AWS (11–12) est reporté ; la leçon 10 suffit comme jalon. Seules les parties « Image Docker » et « CI » de la leçon 12 sont faisables sans AWS, à la demande.

## Architecture cible

```
Navigateur
    │
    ▼
Ingress (Traefik)
    ├── /      → web  (nginx + build React)
    └── /api   → api  (Gunicorn + Flask) ──► postgres
                                         ──► redis
                                         ──► API Strava
```

En local : k3d. Sur AWS : une instance EC2 avec k3s (même Kubernetes, même Ingress).

## Arborescence à obtenir

```
vertex-app/
├── backend/            Flask
├── frontend/           React + TypeScript
├── k8s/                base + overlays/local + overlays/prod
├── infra/stacks/       bootstrap + app
├── .github/workflows/  ci.yml + deploy.yml
├── compose.yaml
└── cours/
```

## À savoir avant de commencer

- **L'API Strava est payante** : depuis juin 2026, un abonnement Strava est requis pour les développeurs « Standard ». Le cours prévoit un mode simulé (`STRAVA_FAKE=1`) pour tout faire sans.
- **AWS (reporté, leçons 11–12) n'est pas totalement gratuit** : les comptes récents ont un système de crédits limité dans le temps. EKS n'est pas utilisé (plan de contrôle facturé à l'heure). Voir la leçon 11.

## Comment suivre

- Coche les étapes, valide la section « Terminé quand », fais un commit par leçon.
- Bloqué ? Demande-moi en citant la leçon et l'étape (« leçon 4, étape 5 »). Je peux aussi relire ton code.
