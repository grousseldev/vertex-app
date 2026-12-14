# 06 — React : la liste

## Objectif

Connexion, bouton de synchronisation, liste paginée.

## Repères Angular → React

| Angular | React |
|---|---|
| Composant + template | fonction qui renvoie du JSX |
| `@Input` / `@Output` | props / fonctions passées en props |
| `signal()` | `useState` (mais le composant entier se réexécute) |
| `computed()` | calcul direct au rendu (`useMemo` si coûteux) |
| `effect()` / `ngOnInit` | `useEffect` (à utiliser peu) |
| Service injectable | hook personnalisé, Context |
| `HttpClient` + RxJS | `fetch` + TanStack Query |
| `@if` / `@for` | `&&`, ternaire, `.map()` avec `key` |

## À lire avant

[Thinking in React](https://react.dev/learn/thinking-in-react) et [You Might Not Need an Effect](https://react.dev/learn/you-might-not-need-an-effect).

## Étapes

- [x] Créer le projet.

```bash
npm create vite@latest frontend -- --template react-ts
```

- [x] Depuis `frontend/` :

```bash
npm install @tanstack/react-query
```

```bash
npm install -D vitest jsdom @testing-library/react @testing-library/dom
```

- [x] Configurer le proxy Vite : `/api` → `http://localhost:5001` (même origine, pas de CORS).
- [x] Remettre `PUBLIC_URL=http://localhost:5173` côté backend.
- [x] `src/api/` : types TypeScript du contrat et fonctions `fetch` (penser que `fetch` ne rejette pas sur un 4xx).
- [x] Hooks : `useMe`, `useTraces(page)`, `useSync`.
- [x] Non connecté : un lien « Se connecter avec Strava » (navigation complète, pas un `fetch`).
- [x] Connecté : prénom, déconnexion, « Synchroniser », liste.
- [x] Composants `ActivityList`, `ActivityCard`, `Pagination`.
- [x] Formater distance, durée, dénivelé, date en `fr-FR`.
- [x] Gérer chargement, erreur, liste vide.
- [x] Après synchronisation, invalider la requête des traces.
- [x] Un test de `ActivityCard`.

## Terminé quand

- [x] Connexion → synchronisation → liste paginée dans le navigateur.
- [x] `npm run build`, `npm run lint` et `npx vitest run` passent.

## Références

- [react.dev/learn](https://react.dev/learn)
- [TanStack Query](https://tanstack.com/query/latest/docs/framework/react/overview)
- [Proxy Vite](https://vite.dev/config/server-options.html#server-proxy)
