---
name: barium-scenes
description: Build and edit time-animated 3D globe scenes in Barium (bariumstudios.com), the no-code CesiumJS "4D video editor", by writing CZML and driving the web page in a browser. Use this whenever the user mentions Barium or bariumstudios.com, or asks for a scene, animation, flight path, voyage, satellite pass, battle map, race, route replay or historical timeline on a 3D globe that should end up in Barium, even if they never say "CZML" or "skill". Also use it to add views, widgets, an event log or a share to an existing Barium scene. Not for writing CesiumJS application code or for working on Barium's own source.
license: MIT
compatibility: Needs Python 3.9+. Works best with a browser the agent can control (Claude in Chrome, Playwright or similar); without one, the user imports the finished file.
metadata:
  author: BariumStudios
  version: "1.0.0"
---

# Building scenes in Barium

Barium is a globe with a timeline. A scene is a set of **objects** (points, labels, models, paths, shapes) that exist, move and turn over scene time, plus **views** (saved cameras), **widgets** (speedometer, altimeter, data read-outs) and an **event log**.

Write the objects as one CZML file and import it; use the page itself for everything else. Placing objects one by one through the page takes many clicks each, while an import places hundreds at exact coordinates and times in one step. CZML cannot hold views, widgets, the event log or share settings, so those are always done in the page.

## Workflow

1. **Plan the shot.** Settle what happens, where, and between which times. Look up real coordinates and times rather than guessing, and tell the user which ones you estimated. Decide how long playback should last: scene duration ÷ playback seconds = the time multiplier. 60–90 seconds is a good default. If the story has both hours and weeks in it, plan one view per stretch, each with its own speed (see "Several speeds in one scene" in `references/ui.md`).
2. **Write the CZML.** Read `references/czml.md` first, and `references/models.md` too if the scene has 3D models or is seen from close to the ground. Barium displays nearly all of CZML but saves only part of it, so a scene can look right today and be broken when reopened.
3. **Run the script.** It fixes what it can, warns about what a save would lose, and prints the names, times, speeds and overview camera you need next:
   ```bash
   python3 scripts/prepare_czml.py draft.czml scene.czml
   ```
   Fix every ERROR, and either fix or knowingly accept every WARNING. Check the printed speed against what the real thing could do: an impossible one means an estimated time or place is wrong, and a speedometer will show it to everyone.

   Keep `scene.ids.json`, written beside the output. It gives the objects the same ids on the next run, which is what keeps views, widgets and the event log connected. Every scene needs its own ids: never copy this file to another scene, use a new output name (or `--new-ids`) for a second one, and give other people the draft rather than the output.
4. **Import it.** Read `references/ui.md` for the exact controls. Check the toast says "Import Successful" and the objects are in the Objects tab.
5. **Set the scene time.** Properties tab → **Set from Object** → pick the object that spans the whole scene. Always do this: without a saved start time, a reopened scene can open at today's date, with nothing in sight. It can leave the clock at the end of the scene and does not set the speed. The first view fixes both.
6. **Add views, then widgets and the event log.** Start with an overview that plays the whole scene, then one view per key stretch. The event log makes moments pop up by itself; views only change when clicked, or by themselves in a share (see "Sharing" in `references/ui.md`).
7. **Watch it.** Take a screenshot at the start, at each key moment and at the end. Look for objects missing, underground or facing backwards, unreadable labels, and a camera pointing at nothing. To fix something, change the draft, run the script again, delete the old folder and import again. The ids are the same, so views, widgets and the event log pick the new objects up.
8. **Save, reload, reopen and compare**, if the user wants it kept. See "Saving" and "Reopening" in `references/ui.md`. The save is finished only when the menu bar says *Saved*, and a view added since the last save is not covered by that word.
9. **Report.** Say what was built, which facts were estimated, and whether it is saved.

## Without a browser you can control

Do steps 1 to 3, then give the user `scene.czml` and short instructions for the rest: **File** → **Import...**, **Set from Object** in the Properties tab, and the views to add, with the values the script printed. Take the control names from `references/ui.md`. Say plainly that you have not seen the scene play, and ask for a screenshot if something looks wrong.

## Ground rules

- **The user signs in, not you.** Building works signed out; saving and opening scenes needs an account. Never type or ask for a password.
- **Ask before saving over a named scene, making a scene shareable or public, or deleting anything you did not make.** Saving a new scene the user asked you to build is fine.
- **Take care in the Open list.** It shows the user's real scenes. The Public and Shareable boxes on each row take effect on one click, and the right-click menu has **Delete** in it. Click only a scene's name, then **Load**.
- **Check what is already open.** If the title in the panel is not "Untitled", or objects are already listed, this is the user's work: add to it, don't clear it.
- **One failed click is not a broken page.** The globe is heavy and the page can lag for seconds. Take a screenshot before trying again; the usual cause is a dialog on top.

## When something is wrong

| What you see | Likely cause |
|---|---|
| Every click times out | A dialog is open: the cookie banner, then "Welcome to Barium!" (**Skip Tours**) |
| Imported, but nothing visible | The clock is outside the objects' times, or the camera is far away. Do step 5, then click the first view, or **Zoom To** on the row |
| Plays in real time, seeming not to move | The speed is 1x. Click a view with a Time Multiplier |
| A field shows an old value, 0 or the wrong sign after typing | See "Entering values" in `references/ui.md` |
| Object flickers out or sits underground | Height is above the ellipsoid, not the ground. Use `heightReference: CLAMP_TO_GROUND` for anything on the surface |
| Long route dips through the Earth | Too few positions. The script adds them; make sure you imported its output |
| Fine before saving, wrong after reopening | It used something a save drops. See the table in `references/czml.md` |
| 3D models missing right after an import | Models from the catalogue or a bucket may load only in a saved scene. Save, reload and reopen. See `references/models.md` |
| View or widget lost its object after reopening | The object's id was not a UUID. The script fixes this; re-import with the script's output |
