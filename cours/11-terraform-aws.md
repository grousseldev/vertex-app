# 11 — Terraform et Terramate sur AWS

## Objectif

Une instance EC2 avec k3s, décrite en code, sans port d'administration ouvert.

## Coût : à lire d'abord

- Compte créé après le 15 juillet 2025 : 100 $ de crédits (jusqu'à 200 $). Le « Free plan » s'arrête après 6 mois ou à l'épuisement des crédits.
- Compte plus ancien : vérifie dans Billing ce qui te reste. Après la première année, compte sur une facturation normale pour EC2.
- Estimation à Paris pour une `t3.small` allumée en continu : environ 20 à 25 $ par mois (instance, IPv4 publique, disque). À vérifier sur le calculateur AWS.
- **Détruis la stack `app` quand tu ne t'en sers pas.**

Choix écartés pour limiter le coût : EKS, RDS, ElastiCache, ALB, NAT Gateway.

## Préparation

- [ ] MFA sur le compte root, ne plus l'utiliser ensuite.
- [ ] Mettre à jour l'AWS CLI (ta version, 2.27, est ancienne).
- [ ] Accès CLI avec des identifiants temporaires (`aws login` ou `aws configure sso`), pas de clé longue durée.
- [ ] Région `eu-west-3`.

## Structure

```
terramate.tm.hcl            (racine du dépôt)
infra/
├── config.tm.hcl           globals + generate_hcl (provider, backend, tags)
└── stacks/
    ├── bootstrap/          état local (ignoré par Git)
    └── app/                état dans S3
```

## Étapes

### Terramate

- [ ] Créer les deux stacks avec `terramate create`.
- [ ] Générer `provider.tf` et `backend.tf` avec `generate_hcl`, puis `terramate generate`.
- [ ] Backend S3 avec `use_lockfile = true` (pas besoin de DynamoDB).
- [ ] Tag par défaut `Project = "traces"` sur toutes les ressources.

### Stack `bootstrap`

- [ ] Bucket S3 pour l'état : versionné, accès public bloqué.
- [ ] `aws_budgets_budget` avec alerte e-mail à 10 $, **crédits exclus** du calcul pour voir la consommation réelle.
- [ ] Fournisseur OIDC GitHub et rôle de déploiement (détaillé en leçon 12).

### Stack `app`

- [ ] VPC par défaut (data source).
- [ ] Security group : entrées 80 et 443 uniquement. Ni 22 ni 6443.
- [ ] Rôle d'instance avec `AmazonSSMManagedInstanceCore`.
- [ ] `aws_instance` : `t3.small`, Ubuntu 24.04 (AMI lue via un paramètre SSM public), disque gp3 de 20 Go chiffré, IMDSv2 obligatoire.
- [ ] `credit_specification` à `standard` (évite les surcoûts CPU des instances `t3`).
- [ ] `user_data` : installation de k3s.

```bash
curl -sfL https://get.k3s.io | sh -
```

- [ ] Elastic IP.
- [ ] Outputs : id d'instance, IP, nom d'hôte `<ip-avec-tirets>.sslip.io`.

### Appliquer

`terramate run` refuse de s'exécuter s'il reste des fichiers non commités : commiter d'abord.

Le bucket doit exister avant l'`init` de `app`, donc `bootstrap` en premier :

```bash
terramate -C infra/stacks/bootstrap run -- terraform init
```

```bash
terramate -C infra/stacks/bootstrap run -- terraform apply
```

Puis `app` :

```bash
terramate -C infra/stacks/app run -- terraform init
```

```bash
terramate -C infra/stacks/app run -- terraform apply
```

- [ ] Déclarer l'ordre entre stacks avec `after`.

- [ ] Se connecter à l'instance.

```bash
aws ssm start-session --target <instance-id>
```

- [ ] `sudo k3s kubectl get nodes`.

## Entre deux sessions

| Option | Coût restant | Au retour |
|---|---|---|
| Arrêter l'instance | disque et IPv4 (quelques dollars par mois) | la redémarrer, tout est là |
| `destroy` de `app` | quasi nul | nouvelle IP : refaire la première installation (leçon 12), mettre à jour l'hôte et Strava, relancer l'import |

## Note architecture

Ton Mac est en `arm64`, l'instance `t3` en `amd64` : les images construites en local ne tourneront pas dessus. La CI s'en charge (leçon 12).

## Terminé quand

- [ ] Le nœud est `Ready`.
- [ ] `destroy` puis `apply` de la stack `app` fonctionne sans intervention.

## Références

- [Terramate](https://terramate.io/docs/)
- [Backend S3](https://developer.hashicorp.com/terraform/language/backend/s3)
- [k3s](https://docs.k3s.io/quick-start)
- [AWS Free Tier](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier.html)
