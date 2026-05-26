Goal
- Add a compact map section to the trip detail page between the hero card and segment list, connecting each big-spot center with straight lines.

Scope
- Show a lightweight overview map on the trip detail page.
- Compute each big-spot center using the same center-point logic used by location-based spot matching: average all OSM node coordinates for a spot.
- Draw big-spot markers and straight polylines in display order.

Non-goals
- No turn-by-turn route rendering.
- No backend API changes.
- No changes to trip create/edit data model.
- No build or automated test execution.

Current facts and constraints
- The project already uses Leaflet in H5 pages and already loads spot OSM JSON with `requestSpotOsm`.
- Backend nearest-spot logic computes a spot center from all OSM node coordinates and uses that center plus bounds/radius for matching.
- Trip detail page already knows all segment spot names and display order.
- User wants the red-line area filled with a map and center points linked by straight lines.

Component map
- `pages/trip/detail.vue`: orchestrates trip detail data and passes big-spot names/order to the map preview.
- `components/trip/TripOverviewMap.vue`: loads spot OSM data, computes centers, initializes Leaflet, and renders markers + straight lines.
- `utils/spot-location-profile.ts`: shared frontend helper for deriving spot center/profile from OSM node coordinates using the backend-compatible rule.

Execution phases
- Phase 1: Add frontend spot-center/profile utility mirroring backend center calculation.
- Phase 2: Build a small H5 overview map component that loads spot OSMs and renders centers + straight polyline.
- Phase 3: Mount the map component in trip detail between hero and segment list, with compact card styling.
- Phase 4: Static-check map component wiring and fallback behavior.

Verification checklist
- Phase 1 -> verify the frontend helper computes center from all OSM node coordinates.
- Phase 2 -> verify the map component renders one marker per big spot and a polyline connecting them in order.
- Phase 3 -> verify trip detail passes ordered segment data into the map preview and places it under the hero card.
- Phase 4 -> verify H5-only Leaflet initialization is guarded and missing OSM data degrades gracefully.

Handoff notes
- This is an overview visualization only; navigation still uses the existing per-segment flow.
