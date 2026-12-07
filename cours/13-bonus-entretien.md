# 13 — Bonus et préparation d'entretien

## Bonus, par intérêt pour le poste

- [ ] **Import en arrière-plan** : file Redis (RQ ou Celery) et un Deployment `worker`. Équivalent de ton job d'import Vertex.
- [ ] **Helm** : transformer les manifestes en chart.
- [ ] **Typage Python** : `mypy` ou `pyright` en CI.
- [ ] **Observabilité** : logs JSON, endpoint de métriques.
- [ ] **Autoscaling** : `HorizontalPodAutoscaler` sur l'API (en local).
- [ ] **Sauvegarde** : `CronJob` de `pg_dump` vers S3.
- [ ] **Services managés** : remplacer Postgres par RDS puis détruire aussitôt (coûte des crédits).
- [ ] **Style des traces** : les trois couches superposées de Vertex.

## Savoir répondre sans notes

### Python / Flask

- Qu'est-ce que le contexte d'application ? Et celui de requête ?
- WSGI, workers Gunicorn, GIL : quel impact sur la concurrence ?
- Comment fonctionne un décorateur ?
- Comment gères-tu les sessions SQLAlchemy et le problème N+1 ?

### React

- Qu'est-ce qui déclenche un nouveau rendu ?
- À quoi sert `key` ?
- Pourquoi éviter certains `useEffect` ?
- État local, Context, cache serveur : comment choisir ?

### Kubernetes

- Différence entre Deployment et StatefulSet ?
- Liveness, readiness, startup ?
- Un pod est en `CrashLoopBackOff` : ta démarche ?
- Requests contre limits ?
- Comment se passe une mise à jour sans interruption ?

### Architecture

- Pourquoi k3s sur EC2 plutôt qu'EKS ici ? Que changerais-tu en production ?
- Quelles sont les limites de ta stack (point de défaillance unique, sauvegardes, secrets) ?

## Présenter le projet

- [ ] Rédiger un README : schéma, choix techniques, compromis assumés.
- [ ] Préparer une démonstration de 5 minutes.
