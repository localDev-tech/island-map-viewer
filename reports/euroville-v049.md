# Euroville browser retest

Game: [E2 World 2D](https://openarcade.lol/e2world2d/), version shown as V0.49.

## Reproduction

1. Enter the world and open Map.
2. Select Euroville.
3. Double-click the marker immediately below the London label.
4. Check the location indicator and compare the ground to the foreground buildings. Leave the scene open and check again after about 20 seconds.

## Observation

The location changed to London · Big Ben. In a 1707 × 876 CSS-pixel browser viewport at device pixel ratio 1.5, the ground on the right looked heavily blurred and enlarged behind relatively sharp foreground buildings. The appearance persisted between screenshots taken about 23 seconds apart.

The Euroville map panel also showed a straight lower edge to the illustrated overlay, with a strip of the underlying blue island map and fragments of artwork visible beneath it.

## Suggested investigation

Check ground texture selection and scale around London, then compare the transforms and bounds of the adjacent ground layers. For the map panel, inspect overlay bounds against the base map at each zoom level.

## Limits

This is a visual observation from a public browser session. The underlying cause and impact on movement remain unverified. The standalone map viewer in this repository is an example of shared-coordinate tiling and is not integrated with E2 World.
