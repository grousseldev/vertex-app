# 10 — Kubernetes : la stack complète

## Objectif

Toute l'application dans k3d, avec une configuration réutilisable pour AWS.

## Étapes

### Données

- [ ] `postgres` : StatefulSet (1 réplica) + Service + `volumeClaimTemplates`.
- [ ] `redis` : Deployment + Service, sans persistance.

### Configuration

- [ ] ConfigMap pour le non sensible (`PUBLIC_URL`, `REDIS_URL`, `STRAVA_FAKE`...).
- [ ] Secret créé hors Git, à partir d'un fichier ignoré (`SECRET_KEY`, `POSTGRES_PASSWORD`, `DATABASE_URL`, identifiants Strava).

```bash
kubectl -n traces create secret generic app-secrets --from-env-file=k8s/secrets.env
```

- [ ] Versionner un `k8s/secrets.env.example`.
- [ ] Comprendre pourquoi un Secret n'est pas chiffré (base64).

### API

- [ ] Deployment `api` avec `initContainer` qui exécute les migrations.
- [ ] `livenessProbe` sur `/api/health`, `readinessProbe` sur `/api/ready`. Comprendre pourquoi la base n'est pas dans la liveness.
- [ ] `resources.requests` et `limits` sur chaque conteneur (la cible AWS n'a que 2 Go).
- [ ] Ingress : `/api` → `api`, `/` → `web`.

### Kustomize

- [ ] Réorganiser :

```
k8s/
├── base/               manifestes communs + kustomization.yaml
└── overlays/
    ├── local/          images :dev, PUBLIC_URL=http://localhost:8080
    └── prod/           images GHCR, hôte, TLS
```

- [ ] Utiliser `images:` et `configMapGenerator` dans les overlays. Nommer les images `traces-api` et `traces-web` dans la base.
- [ ] Construire `traces-api:dev` et l'importer dans k3d, comme le front en leçon 09.

```bash
kubectl apply -k k8s/overlays/local
```

## Exercices

- [ ] Supprimer le pod Postgres : les données survivent.
- [ ] Arrêter Redis (`scale --replicas=0`) : observer la readiness.
- [ ] Passer l'API à 2 réplicas : que se passe-t-il avec les migrations et les sessions ?
- [ ] Mettre une limite mémoire trop basse et reconnaître un `OOMKilled`.

## Terminé quand

- [ ] **Jalon local** : connexion, import, liste et carte sur `http://localhost:8080`.
- [ ] `k3d cluster delete traces` puis recréation en moins de 5 commandes (les noter dans le README du projet).

## Références

- [Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
