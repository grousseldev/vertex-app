# 09 — Kubernetes : les bases

## Objectif

Comprendre les objets de base en déployant le front seul.

## Vocabulaire à chercher

| Objet | Rôle en une ligne |
|---|---|
| Pod | un ou plusieurs conteneurs, jetable |
| Deployment | maintient N pods et gère les mises à jour |
| Service | nom DNS stable devant des pods |
| Ingress | routage HTTP depuis l'extérieur |
| ConfigMap / Secret | configuration |
| PersistentVolumeClaim | stockage |
| Namespace | cloisonnement logique |

Idée centrale à comprendre : état désiré et boucle de réconciliation.

## Étapes

- [x] Arrêter la stack Compose (conflit de port 8080).
- [x] Créer un cluster.

```bash
k3d cluster create traces -p "8080:80@loadbalancer"
```

- [x] Construire `traces-web:dev` puis l'importer (le cluster ne voit pas les images de ton Docker).

```bash
k3d image import traces-web:dev -c traces
```

- [x] Écrire à la main `namespace.yaml`, `web-deployment.yaml`, `web-service.yaml`, `ingress.yaml` dans `k8s/base/`.
- [x] nginx refuse de démarrer si l'hôte `api` n'existe pas : créer tout de suite le Service `api` sur le port 8000 (sans pods derrière).
- [x] Appliquer avec `kubectl apply -f k8s/base/`.

## Exercices

- [x] `kubectl get pods,svc,ingress -n traces`
- [x] `kubectl describe pod`, `kubectl logs`, `kubectl exec -it`
- [x] Supprimer un pod et observer.
- [x] Passer à 3 réplicas.
- [x] Mettre un tag d'image inexistant, diagnostiquer, puis `kubectl rollout undo`.
- [x] `kubectl port-forward` sur le Service.
- [x] Casser le `selector` du Service et trouver la cause avec `kubectl get endpointslices`.
- [x] Installer `k9s` (facultatif).

## Terminé quand

- [x] La page React s'affiche sur `http://localhost:8080` (sans API).
- [x] Tu sais expliquer le chemin Ingress → Service → Pod.

## Références

- [Concepts Kubernetes](https://kubernetes.io/docs/concepts/)
- [Tutoriel interactif](https://kubernetes.io/docs/tutorials/kubernetes-basics/)
- [k3d](https://k3d.io/)
