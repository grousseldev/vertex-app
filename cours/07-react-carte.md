# 07 — React : la carte

## Objectif

Afficher les traces de la page courante sur une carte liée à la liste. Même principe que `map.component.ts` de Vertex, en déclaratif.

## Étapes

- [ ] Installer.

```bash
npm install leaflet react-leaflet @mapbox/polyline
```

```bash
npm install -D @types/leaflet @types/mapbox__polyline
```

- [ ] Composant `TraceMap` : `MapContainer`, `TileLayer` OpenStreetMap avec attribution, une `Polyline` par trace.
- [ ] Importer le CSS de Leaflet et donner une hauteur explicite au conteneur (sinon carte vide).
- [ ] Ignorer les traces sans `polyline` sur la carte, les garder dans la liste.
- [ ] Mise en page : liste à gauche, carte à droite.
- [ ] Recadrer sur l'ensemble des traces au changement de page. Piste : un composant enfant utilisant `useMap`.
- [ ] Remonter l'état `selectedId` et `hoveredId` dans le parent commun (« lifting state up »).
- [ ] Clic dans la liste → trace mise en avant et zoom dessus.
- [ ] Clic sur la carte → carte de la liste mise en évidence et défilement (`useRef`).
- [ ] Observer les rendus avec React DevTools, mémoïser le décodage des polylines.

## Piège

Les props de `MapContainer` (`center`, `zoom`) ne sont lues qu'à la création.

## Terminé quand

- [ ] La sélection fonctionne dans les deux sens.
- [ ] Changer de page remplace les traces sans recréer la carte.

## Références

- [React Leaflet](https://react-leaflet.js.org/docs/start-introduction/)
- [Sharing State Between Components](https://react.dev/learn/sharing-state-between-components)
