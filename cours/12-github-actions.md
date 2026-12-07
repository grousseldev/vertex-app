# 12 — GitHub Actions : CI et déploiement

## Objectif

Vérifications sur chaque PR, déploiement automatique sur `main`.

## CI (`.github/workflows/ci.yml`)

- [ ] Job backend : `ruff`, `pytest` avec des `services` Postgres et Redis.
- [ ] Job frontend : `npm ci`, lint, tests, build.
- [ ] Job infra : `terraform fmt -check`, `terraform validate`, code Terramate généré à jour, `kubectl kustomize` sur les deux overlays.
- [ ] Caches `uv` et `npm`.

## Accès AWS par OIDC (stack `bootstrap`)

Aucune clé AWS dans GitHub.

- [ ] Restreindre la condition `sub` à ton dépôt et à la branche `main`.
- [ ] Attention au format : les dépôts créés après le 15 juillet 2026 incluent des identifiants numériques.

```
repo:OWNER@OWNER_ID/REPO@REPO_ID:ref:refs/heads/main
```

```bash
gh api repos/OWNER/REPO --jq '"\(.owner.id) \(.id)"'
```

- [ ] Permissions du rôle : `ssm:SendCommand` (document `AWS-RunShellScript`, instances taguées `Project=traces`) et `ssm:GetCommandInvocation`. Rien d'autre : ce droit équivaut à un accès root sur l'instance.

## Première installation sur l'instance (une fois)

- [ ] Créer le namespace et le Secret via une session SSM (valeurs de production différentes du local, ne pas les laisser dans l'historique du shell).
- [ ] Installer [cert-manager](https://cert-manager.io/docs/installation/) et un `ClusterIssuer` Let's Encrypt (solveur HTTP-01, `traefik`). Mettre au point avec l'environnement *staging* de Let's Encrypt pour ne pas épuiser les quotas.
- [ ] Overlay `prod` : hôte `sslip.io`, TLS, `PUBLIC_URL=https://...`, cookie `Secure`.
- [ ] Application Strava : « Authorization Callback Domain » = ton hôte `sslip.io`.
- [ ] En `STRAVA_FAKE=1`, n'importe qui peut ouvrir une session : acceptable seulement avec des données factices.

## Déploiement (`.github/workflows/deploy.yml`)

- [ ] Job `build` : construire les deux images en `linux/amd64`, les pousser sur GHCR avec le tag `${{ github.sha }}` (`permissions: packages: write`, nom en minuscules).
- [ ] Rendre les deux packages GHCR publics (sinon il faut un `imagePullSecret`).
- [ ] Job `deploy` : `permissions: id-token: write`, `aws-actions/configure-aws-credentials`, puis :

```bash
(cd k8s/overlays/prod && kustomize edit set image traces-api=ghcr.io/OWNER/traces-api:$GITHUB_SHA traces-web=ghcr.io/OWNER/traces-web:$GITHUB_SHA)
MANIFEST=$(kubectl kustomize k8s/overlays/prod | base64 -w0)
COMMAND_ID=$(aws ssm send-command \
  --instance-ids "$INSTANCE_ID" \
  --document-name AWS-RunShellScript \
  --parameters "commands=[\"set -e\",\"echo $MANIFEST | base64 -d | k3s kubectl apply -f -\",\"k3s kubectl -n traces rollout status deploy/api --timeout=90s\"]" \
  --query Command.CommandId --output text)
aws ssm wait command-executed --command-id "$COMMAND_ID" --instance-id "$INSTANCE_ID"
```

- [ ] `INSTANCE_ID` en variable de dépôt.
- [ ] En cas d'échec, afficher la sortie avec `aws ssm get-command-invocation`.

## Terminé quand

- [ ] Un merge sur `main` met l'application à jour en HTTPS.
- [ ] Une PR avec un test cassé est rouge.

## Références

- [OIDC GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- [configure-aws-credentials](https://github.com/aws-actions/configure-aws-credentials)
- [Publier des images Docker](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images)
