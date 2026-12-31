# Lindbergh 1927

Source of [this scene](https://bariumstudios.com/share/ff8d0251-5ccd-4a55-972b-7ef82e1bfcba): New York to Paris, 20–21 May 1927, in about 75 seconds. Built with the [barium-scenes skill](../../skills/barium-scenes/SKILL.md).

To make your own copy, from this folder:

```bash
python3 make.py
python3 ../../skills/barium-scenes/scripts/prepare_czml.py draft.czml scene.czml --playback 64
```

`make.py` holds the waypoints, captions and event texts, and writes `draft.czml`. The second command writes `scene.czml`, the file to import into Barium, and `scene.ids.json`, which keeps the ids the same when you build it again. Those ids belong to your scene, so share the source rather than these files.

## Made in the page, not in the CZML

- **Scene time**: Set from Object → Spirit of St. Louis, then Stop Date typed as 1927-05-21T23:15:00Z, 7 minutes before the objects end, so the finished route stays on screen. Playhead set to **End**.
- **Speedometer**: Spirit of St. Louis, km/h.
- **Event log**: all 10 captions.
- **Share**: Auto Play Views on.
- **Views**, all of type Range with Animate Timeline on:

| Order | Name | Longitude | Latitude | Range | Timestamp | Multiplier | Next View At | Fly to |
|---|---|---|---|---|---|---|---|---|
| 0 | Whole flight | -52 | 59 | 5,500,000 m | 1927-05-20T11:52:01Z | 2000 | 1927-05-20T14:00:00Z | 0 s |
| 1 | Up the coast | -65 | 47 | 1,700,000 m | 1927-05-20T14:00:00Z | 2000 | 1927-05-21T02:30:00Z | 3 s |
| 2 | Over the Atlantic | -38 | 55 | 2,400,000 m | 1927-05-21T02:30:00Z | 2000 | 1927-05-21T14:30:00Z | 3 s |
| 3 | Ireland to Paris | -6 | 52 | 900,000 m | 1927-05-21T14:30:00Z | 1200 | none | 3 s |

## Facts and estimates

Takeoff and landing times are from the [PBS timeline](https://www.pbs.org/wgbh/americanexperience/features/lindbergh-transatlantic-flight-new-york-paris). Takeoff is read as UTC-4, which fits the 33½-hour total. Most times and positions in between are estimates, the path over the ocean is a great circle, and heights are approximate.
