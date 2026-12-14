# 07 — React : la carte

## Objectif

Afficher les traces de la page courante sur une carte liée à la liste. Même principe que `map.component.ts` de Vertex, en déclaratif.

## Étapes

- [x] Installer.

```bash
npm install leaflet react-leaflet @mapbox/polyline
```

```bash
npm install -D @types/leaflet @types/mapbox__polyline
```

- [x] Composant `TraceMap` : `MapContainer`, `TileLayer` OpenStreetMap avec attribution, une `Polyline` par trace.
- [x] Importer le CSS de Leaflet et donner une hauteur explicite au conteneur (sinon carte vide).
- [x] Ignorer les traces sans `polyline` sur la carte, les garder dans la liste.
- [x] Mise en page : liste à gauche, carte à droite.
- [x] Recadrer sur l'ensemble des traces au changement de page. Piste : un composant enfant utilisant `useMap`.
- [x] Remonter l'état `selectedId` et `hoveredId` dans le parent commun (« lifting state up »).
- [x] Clic dans la liste → trace mise en avant et zoom dessus.
- [x] Clic sur la carte → carte de la liste mise en évidence et défilement (`useRef`).
- [x] Observer les rendus avec React DevTools, mémoïser le décodage des polylines.

## Piège

Les props de `MapContainer` (`center`, `zoom`) ne sont lues qu'à la création.

## Terminé quand

- [x] La sélection fonctionne dans les deux sens.
- [x] Changer de page remplace les traces sans recréer la carte.

## Références

- [React Leaflet](https://react-leaflet.js.org/docs/start-introduction/)
- [Sharing State Between Components](https://react.dev/learn/sharing-state-between-components)
