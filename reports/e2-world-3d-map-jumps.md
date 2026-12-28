# E2 World 3D — map jump playtest

Date: 28 December 2026 (UTC)
Game: https://openarcade.lol/e2world/
Environment: Chromium browser, 1036 × 850 and 1366 × 768 desktop viewports. Also checked map opening at 390 × 844 emulated viewport. No physical mobile device tested.

## Main finding — map labels and jump results can disagree

1. Open the map using M or the Open the map button.
2. The map says “double-click anywhere to go there.”
3. At 1366 × 768, double-click the center of the visible Tawny Square label (approximately x=450, y=468).
4. The map closes and the jump notification reads “Main Street / Map jump.” Repeat by reopening the map.
5. Double-click the Comedy Club label (approximately x=570, y=455). The notification reads “Somewhere on E2 / Map jump.”
6. Double-click La Cantina (approximately x=725, y=428). The notification reads “La Oficina / Map jump.”

At 1036 × 850, double-clicking the Chateau label (approximately x=280, y=400) repeatedly produced “Main Street / Map jump.” Some locations did match, including Crystal Lake and Pine Forest. Coordinates are viewport dependent. The artwork and label placement may not correspond exactly to the underlying jump regions.

Expected: a double-click on a visible named location should take the player to that location or clearly show the destination before jumping.
Suggestion: align label anchors with the map's coordinate mapping, or make named labels snap to their destination. Check map scaling at multiple viewport sizes.

## Other observations

- W, A, S and D moved the avatar in the 3D scene.
- At Pine Forest I walked forward toward a tree. The view moved closer and then changed little on continued forward input. This is a visual observation, and does not establish collision behavior for all trees.
- The map opened at a 390 × 844 emulated viewport. Its labels were small at that size.
- Some map jumps matched the visible label, including Crystal Lake, Pine Forest and Starvard University.

## Screenshots

- [Tawny Square on the map](assets/e2-world-3d/e2-world3d-map-before-tawny.jpg)
- [Main Street jump result](assets/e2-world-3d/e2-world3d-tawny-result.jpg)
- [Map at 1036 × 850](assets/e2-world-3d/e2-world3d-map-crystal-lake.jpg)
- [Château jump result](assets/e2-world-3d/e2-world3d-chateau-map-jump.jpg)

## Verification limits

Screenshots were captured during the local test. No game source, server state, or real payout was verified.
