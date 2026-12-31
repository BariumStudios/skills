# CZML for Barium

## Contents
- What survives a save
- How to animate things
- Skeleton
- Recipes
- Coordinates and time

## What survives a save

A fresh import can show more than a saved scene keeps. This table is what comes back after saving and reopening.

| Survives | Does not survive | Do this instead |
|---|---|---|
| One fixed position; time-tagged `cartographicDegrees` | Position given as a list of intervals | One object per place, each with its own `availability` |
| | Position that is a `reference` to another object | Copy the positions, or put the label on the moving object itself |
| Straight-line motion between samples | `LAGRANGE` / `HERMITE` smoothing (goes straight on reload) | The script replaces the curve with extra samples |
| `velocityReference: "#position"`, fixed and time-tagged `unitQuaternion` | | |
| `availability`, including several intervals | Any other property in intervals (`show`, `text`, colour) | One object per state, split with `availability` |
| Numeric time series in `properties` | Single values and text in `properties` | Put facts in `description` |
| Fixed sizes, colours and text | Sizes, colours or radii that change over time | Several objects with `availability` as steps |
| | `viewFrom` | A Range view |
| Glow, dash, outline and arrow on a **`path`** | The same materials on a `polyline` (become a plain colour) | Use a `path` on a moving object, or accept a plain colour |
| Solid colour on shapes | Stripe, grid, checkerboard, image (come back plain) | `solidColor` |
| point, label, billboard, model, path, polyline, polygon, rectangle, ellipse, wall, box, cylinder, ellipsoid | corridor, polylineVolume, plane, tileset (gone on reload) | polygon, wall or wide polyline |
| Ids that are UUIDs | Any other id: replaced by a new random one on **every** save, so views and widgets lose their object | The script converts ids. Never make them up from names: ids must not repeat between scenes |

## How to animate things

So animation in Barium comes down to four tools. Design the scene around them:

1. **Movement**: time-tagged positions.
2. **Facing**: orientation.
3. **Appearing and disappearing**: `availability`. This also covers changing text, colour or size: use one object per state.
4. **Data**: numeric series in `properties`, shown by a Data widget.

A camera move is a view, not CZML.

## Skeleton

The first packet must be the document. Its clock sets where the timeline goes on import and how fast it plays. Readable ids are fine: the script turns them into UUIDs, and remembers them in `scene.ids.json`.

```json
[
  {"id": "document", "name": "Dulles survey", "version": "1.0",
   "clock": {"interval": "2026-06-01T12:00:00Z/2026-06-01T12:10:00Z",
             "currentTime": "2026-06-01T12:00:00Z", "multiplier": 10}},
  {"id": "aircraft", "name": "Survey aircraft",
   "description": "Leaves Dulles at 12:00 UTC.",
   "availability": "2026-06-01T12:00:00Z/2026-06-01T12:10:00Z",
   "position": {"epoch": "2026-06-01T12:00:00Z",
                "cartographicDegrees": [0, -77.45, 38.95, 3000,  600, -75.2, 39.9, 3000]},
   "orientation": {"velocityReference": "#position"},
   "point": {"pixelSize": 12, "color": {"rgba": [255, 160, 0, 255]}},
   "label": {"text": "Survey 1", "font": "16px sans-serif", "pixelOffset": {"cartesian2": [0, -24]}},
   "path": {"width": 4, "leadTime": 0, "trailTime": 600,
            "material": {"polylineGlow": {"glowPower": 0.25, "color": {"rgba": [0, 220, 255, 255]}}}}}
]
```

The document's `name` becomes the folder's name. Give every object a `name`: it is what you will look for in every dropdown.

## Recipes

**Place on the ground**: add `"heightReference": "CLAMP_TO_GROUND"` to the point, label, billboard or model.

**Markers cut in half or hidden**: a point at sea or on a slope is partly covered by the surface. Add `"disableDepthTestDistance": 5000000` to the point and its label. They then show in full from up to 5,000 km away, but also through hills.

**Area on the ground**: leave `height` off a polygon, rectangle or ellipse and it drapes over the terrain. `"height": 0` puts it at sea level, under any hill.

**Event for the event log**: the log lists objects that have both a `description` and an `availability`, and posts the description when the availability starts. Add one to a marker at the place it happened.

**Moments that pop up**: labels that all stay pile on top of each other when seen from far away. For each moment use two objects: a pin (point only) that stays to the end, and a caption (label and `description`) that ends when the next one starts. Playback seconds are scene seconds ÷ multiplier, so give a caption at least 2 of them. For a moment too close to the next, give the pin the description and skip the caption: the event log still posts it.

**Caption that changes**: one label object per text at the same place, with availabilities that meet end to end. Both ends of an availability count, so at the exact second of the change both captions show, one on top of the other. It passes unseen in playback, but not when paused there, as the event log's clock buttons do. To avoid it, end each caption one second before the next starts.

**Data over time**: `"properties": {"temperature": {"epoch": "…", "number": [0, 12.5, 600, 14.1]}}`. Avoid names starting with `_`.

**3D model**: `"model": {"gltf": "https://…/file.glb", "minimumPixelSize": 64}`. A file elsewhere must be public and allow other sites to load it, so check the URL first. Models in Barium's catalogue or the user's buckets can be linked too, but may not show until the scene is saved and reopened: read `models.md`. Never invent a model URL.

**Pause during a route**: repeat the same coordinates at the arrival and departure times. Do the same at the end to park the main object for 3 or 4 playback seconds (at 2000x, about two hours), so that the final moment is seen and one object spans the whole scene.

## Coordinates and time

- Order is **longitude, latitude, height**. Swapping the first two is the commonest mistake; the script catches it only when a latitude is over 90.
- Height is metres above the WGS84 ellipsoid, up to about 100 m different from sea level. Convert feet (× 0.3048).
- Times are ISO 8601 in UTC, ending in `Z`. Convert local times yourself and say so.
- The timeline covers the years 100 to 6000.
- Files are limited to 15 MB. Thin dense tracks to a sample every few seconds.
