# Driving the Barium page

Names in **bold** are accessible names or visible text. Prefer finding controls by name; use screenshots to judge the globe, which is a canvas with nothing inside it to read. Barium changes over time: if a control is not where this says, look for its name.

## Contents
- First load
- Importing a file
- Finding and framing objects
- Entering values
- Scene time
- Views
- Widgets
- Event log
- Playback
- Saving
- Sharing
- Reopening

## First load

Answer the cookie banner first (choose **Decline** unless the user says otherwise), then **Skip Tours**. Until both are gone, nothing behind them takes a click. Use a window at least 1100 pixels wide: in a small one the welcome dialog's buttons can fall off the screen.

## Importing a file

**File** → **Import...** opens **Data Importer**. Put the file into its file input with your browser tool's upload feature. If there is none, or it cannot reach your file, run this in the page, with the file's contents pasted in as `czml`:

```js
const czml = [ /* contents of scene.czml */ ];
const input = document.querySelector('[role=dialog] input[type=file]');
const data = new DataTransfer();
data.items.add(new File([JSON.stringify(czml)], 'scene.czml', { type: 'application/json' }));
input.files = data.files;
input.dispatchEvent(new Event('change', { bubbles: true }));
```

The upload tool may report that the input holds 0 files even though it worked. Go by the dialog: it shows **CZML Style Properties** and **Import** can be pressed.

Then press **Import** and wait for "Import Successful". The extension must be `.czml`.

Everything arrives in one folder in the **Objects** tab. The import also moves the clock and speed, and may start playing: press **Pause**.

To replace an import, delete its folder first and answer **Yes**. Check the folder's name in the question before you do. Afterwards compare the event log's count with the number of events: an event whose description moved to another object (from a caption to its pin, say) drops out of the log and has to be added again.

## Finding and framing objects

**Expand Folders** shows every row. Each row has **Toggle Visibility**, **Zoom To** and **Delete**. **Zoom To** frames the object, opens its properties panel, and follows any object that has a position, even one that stands still. Clicking a row opens its properties; clicking it again closes them.

## Entering values

- **Dropdowns**: click the box, then the option. A long list such as **Set from Object** or a widget's **Object** has a filter box at the top: click it and type part of the name. Without one, typing does nothing.
- **Number fields** (coordinates, range, fly-to, multiplier): **triple-click** to select what is there, type, then Tab. Select-all by keyboard does not work in every browser tool. Filling the field in one go often leaves `0` or nothing.
- **Negative numbers** (every western longitude, every southern latitude): press each key on its own, `-` then `4` then `0`. Typed or pasted in one go, `-40` is refused and the field stays empty. Typed over a value that is not selected, the minus is dropped without a word and `-40` becomes `40`.
- Never press **Home** or **End** in a number field: they set it to its lowest or highest value, such as -180.
- **Date fields**: accept ISO 8601 such as `2026-06-01T12:00:00Z`. The first click opens a calendar and takes the cursor out of the field, so anything typed then is lost without a sign. Click, wait half a second, **triple-click**, type (in one go is fine here), press **Enter**. The calendar stays open and covers the fields near it, so fill in dates last and close it by clicking an empty part of the dialog. The display follows the user's own time zone, so it may not look like UTC.
- **Read every field back** before pressing Create or Update View. The dialog accepts a range of `0 m` or an unchanged date without a word.
- **Escape** closes the whole dialog and loses what was typed, so use it only to close a dropdown that is open.

## Scene time

**Properties** tab → **Set from Object** → choose the object → **Apply**. This sets **Start Date** and **Stop Date** together and is more reliable than typing them. If the clock was outside the scene, it moves to the start or the stop. Go back by clicking the first view. **End** or **Loop** under Playhead Properties sets what happens at the stop.

With **End**, type a **Stop Date** a little before the objects end. If both end at the same instant, every object vanishes at the last moment and playback stops on an empty globe.

The panel is long and does not always scroll as far as asked, so take a screenshot before clicking a control lower down.

The Properties tab also has Terrain, Tileset (**Buildings**, **Photorealistic**), Skybox, Shadows, **Sun Lighting** (shades the night side) and the Share switches.

## Views

**Views** tab → **View** opens **Create New View**. Only the name is required.

| Type | Use for | Notes |
|---|---|---|
| **Range** | Overview of a place or a whole route | Longitude, Latitude and Range in metres. Looks from the south-west, slightly down; the camera ends up about 1.7 times the range away. The script prints values for the whole scene. |
| **Object** | Riding along with something at close to real speed | Pick it from the dropdown. A point or label is followed from only about 100 m, with no way to set it, so on a long route at high speed the ground is a blur: use Range views instead. Picking the object moves the camera at once |
| **Camera** | An exact angle, or north at the top | Saves the camera as it is now, so frame the shot before opening the dialog. See "Framing a Camera view" |

- **Longitude, Latitude and Range** ignore pasted or bulk-typed text and Select All. Send one key at a time (`- 6 5 Tab`). To replace a value, triple-click it and press Backspace first. Read the values before pressing Create or Update View: a wrong one is quietly limited to the nearest allowed number, such as -180.
- **Timestamp** is filled with the clock's time *when the dialog opened*. If the scene was playing, that is an arbitrary moment. Pause first or type the time. Set the first view one second after the scene starts: saved times are rounded slightly, and an object can be missing at the exact first instant of a reopened scene.
- **Time Multiplier** is the speed in this view. **Animate Timeline** starts playback.
- The event log covers the top left of the globe and widgets the bottom left. If the route runs behind them, move the Range centre up and to the left (north-west for an ocean crossing), which moves the route down and to the right.
- **The thumbnail is whatever is on screen when you press Create or Update View**, not the view's own picture. When all views are made, click each card, wait for the camera, press **Pause**, then pencil → **Update View** without changes. Do this before saving.
- **Order** sets the sequence, starting at 0. It fills itself in for each new view.
- **Fly To Duration** of 2–3 seconds gives a smooth move.
- For a share that plays by itself: give each view but the last a **Next View At** time, turn on **Animate Timeline** in each, and turn on **Auto Play Views** under Share. Each time must be after that view's timestamp.

Click a view's card to go to it. Do this for each one and take a screenshot. In a reopened scene the view name above the arrows under the globe can lag behind a click on a card. Judge by the globe, not by that name.

A Range view also stops anyone from zooming out beyond its range, and the limit stays until another type of view is opened. A Camera view has no limit.

### Framing a Camera view

For a shot close to the ground, see "Framing close to the ground" in `models.md`.

Dragging the globe to an exact position is hard. Let **Zoom To** do it:

1. Import a second, temporary file with one nearly transparent square **polygon** per view, centred where the camera should look. Give it no `position`: Zoom To follows an object that has one, and a Camera view saved while following gets a wrong position. The readout at the globe's top right says **AGL** when the camera is free and **RNG** when it is following.
2. Press **Zoom To** on a square, close the properties panel, and check the picture. North is up. With the scene panel open in a 1280x800 window, the picture reaches about as far up and down from the centre as the distance from the square's centre to its corner, and 1.7 times that to each side.
3. Put the centre north-west of the action, so the event log covers empty ground.
4. Create the view, or open an existing one with the pencil, choose **Camera**, and save it.
5. Delete the temporary folder before saving the scene.

If the camera will not go far enough out, a Range view is limiting it: click a Camera view first.

### Several speeds in one scene

One speed cannot show both an hour and a month. Give each stretch its own view with its own **Time Multiplier**, and set **Next View At** to the next view's **Timestamp**. Setting it turns on **Animate Timeline** by itself.

## Widgets

**Open a panel** (the yellow +) → **Widgets** → **Add Speedometer**, **Add Altimeter** or **Add Data**. A new widget has no object and shows a dash until you pick one under **Object**. The speedometer lists only moving objects; Data lists only objects with a numeric series.

The panel replaces the scene manager. Get back with **Open a panel** → **Scene**.

## Event log

**Open a panel** → **Event Log** → open **Objects**, tick the box at the top of the list to take them all or click single options, close the list with its **✕** (Escape does not always close it), then **Add**. Only objects with both an availability and a description are listed. Leave out the main object if its description only repeats the first event.

Each row under **In the log** has a clock button, **Move the timeline to when … posts**, which jumps to that exact moment. This is the quickest way to check key moments, and to compare a scene before and after saving. The bin beside it removes the event, so take care which one you click.

## Playback

**Play**, **Pause** and **Rewind** are under the globe. The speed shows beside the clock only when it is not 1x; click it to type another. At 1x, press fast-forward once to make it appear, or click a view. To see a given moment, use the event log's clock buttons, a view with that timestamp, or click the timeline. Pause before editing: the clock keeps running behind dialogs.

## Saving

The user must be signed in: their initial or picture is at the top right.

1. **File** → **Save Scene…**. A scene never saved opens **Name Your Scene**. If the item already names a scene, such as "Save Lindbergh Scene", pressing it saves over that scene: stop and ask.
2. Type a name of at least 3 letters. Leave **Sharable Scene** and **Public Access Scene** off unless the user asked to share. Off is private.
3. Press **Save** and wait until the menu bar says *Saved*. The panel title changes to the new name at once, while the menu bar still says *Unsaved* and a thin bar runs under the toolbar: the save is not finished, so do not reload. Allow 10 to 20 seconds for 20 objects, and over a minute for 100. The "Save Successful" message is gone after a few seconds and easy to miss; *Saved* appears only if everything was saved. If it stays *Unsaved*, look for "Save Failed".

- Never use **File** → **New** → **Scene...**, or **New** in the Open list, to save: "Create Scene" starts an empty scene and clears the globe.
- **Save As...** makes a copy, and is greyed out when nothing has changed.
- **A named scene saves itself** a few seconds after its objects change, without being asked. Work on a copy if the user's saved scene must stay as it is.
- Adding a view, changing the Stop Date, or End and Loop, does not turn *Saved* into *Unsaved* and is not saved by itself: a new view was gone after a reload. Press **Save … Scene** anyway, wait as long as the first save took, and check the value after a reload.
- Signed out, **Save Scene…** offers **Sign in and save**. Press it, ask the user to sign in on the page that opens, and wait. They come back to the whole scene (objects, views, widgets, event log) with **Name Your Scene** already open: carry on at step 2. The camera and clock may have moved, which does no harm.

## Sharing

Only when the user asks. Two switches in **Name Your Scene**, or two boxes on the scene's row in **File** → **Open...**, where one click takes effect at once:

- **Sharable** (**Shareable** in the list) is enough for a link: anyone who has it can open the scene without an account. The save dialog then offers a **Custom Link**, filled in from the name.
- **Public** is separate. Leave it off unless the user asks for it by name.

Selecting a shared scene in the list shows **Copy Share URL**, **Open Shared Scene** and **Copy Iframe Code**.

What visitors see is set under **Properties** → **Share**: the timeline, event log, widgets and descriptions, **Allow Interaction**, **Auto Play Views** and a **Disclaimer**, shown for a few seconds when the share opens. Use the disclaimer to say what is estimated.

A share opens on the first view. With **Auto Play Views** on, it moves to the next view at each **Next View At**. After the last view without one, the camera stays there: with **Loop**, the whole scene then plays again under that camera, so choose **End**.

Open the link and watch it to the last second before giving it to the user.

## Reopening

Before saving, click the first view, press **Pause**, and take a screenshot at five or six events with the event log's clock buttons. Note the captions, speed and event count in each. Then reload the page and:

1. **File** → **Open...** lists the user's scenes. The panel takes a few seconds after a reload.
2. If you do not see the name, go through the pages with the arrows below the list. Check **Created** too, as names can repeat.
3. Click the scene's **name**, never the boxes in its row: **Public** and **Shareable** change the moment they are clicked. Do not right-click a row: that menu has **Delete** in it.
4. Press **Load**, at the bottom right. The scene opens within a few seconds on its first view and starts playing if that view animates.
5. Pause, press the same clock buttons and compare: objects and captions, trail, speedometer, event log count, views, start and stop. Times can be under a millisecond off, which is normal: the clock may read 3:29:59 where it read 3:30:00.

This comparison is the only real proof that nothing was lost. A blank white globe with the objects still right means the map imagery did not load, not that the save failed.
