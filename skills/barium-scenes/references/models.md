# 3D models in Barium

What worked when building, saving and reopening a street-level scene with 23 models.

## Contents
- Where models come from
- Linking models in the CZML
- Preparing a file
- Placing models at street level
- Shadows
- Framing close to the ground
- Loops

## Where models come from

**Edit** → **Models** opens **Buckets**. **Public Models** is Barium's catalogue; the user's own buckets are listed below it. Each row shows the model's id, an eye (preview) and a licence or delete button. Check the licence, and look at each preview: sizes differ, and many catalogue cars are smaller than real ones.

To upload, press **New Bucket**, then the upload icon on the bucket's row, give the file, and press **Upload**. Ask first: uploads count toward the account's storage. Give a new version of a file a new name, so the two rows can be told apart.

## Linking models in the CZML

`gltf` takes the link that Barium itself shows for a model:

```json
"model": {"gltf": "<link copied from Barium>", "scale": 1.2, "shadows": "ENABLED"}
```

To get the link, attach one model from the bucket to any object by hand (**Add Graphics** → **Model** → **Model Retrieval Options** → **Bucket Asset** → **Select Model** → tick), then copy `uri` from **Open Spatial Formats**. For another model in the same bucket, swap the id at the end for the one in the Buckets list. Never make a link up.

**A linked model can be missing right after the import.** Save the scene, reload and reopen it: the reopened scene loads every model. Do not move or replace objects because of models missing before that.

Survives a save: the link, `scale`, `shadows`, fixed and time-tagged orientation, and animations inside the file, which play by themselves. Not tested: whether someone who is signed out sees bucket models in a shared scene. Check that before sharing one.

## Preparing a file

- Metres, lowest point at height 0, nose toward **glTF +Z** (Blender's -Y). With an orientation, the object's x axis is its nose, y its left side and z its top.
- Aim for a few MB and under 50,000 triangles.
- Moving parts (rotor, flashing lamps) go in as animations. Make each clip's length divide the loop's length evenly.
- **No see-through parts that cast shadows**: a faint rotor blur disc drew a solid black shadow. Use real blades.

## Placing models at street level

- Turn on **Tileset** → **Photorealistic** in Properties. It looks good from about 20 to 100 m up and melted closer to the ground.
- Give explicit heights. Start from surveyed ground height turned into ellipsoid height (height above sea level plus the geoid height, which is negative in most of the USA), then correct by eye.
- **Judge height by the shadow.** A gap between wheels and shadow means the car floats; no shadow at all means it is sunk. Two roads side by side can need different corrections, by half a metre or more.
- For a car on its side, use a roll of 90 and lift it by half its width.
- For vehicles that leave and come back, give each two position runs and two `availability` spans, and make the jump out of shot or under a bridge.

## Shadows

**Properties** → **Shadows**: **Objects** on, **Terrain** off. With **Soft Shadows** on, fine stripes covered the road; with it off, and **Shadow Display Distance** at 150 m, the picture was clean. A distance far beyond the shot also makes shadows coarser.

Photorealistic imagery has its own shadows. Pick a date and time of day that puts the sun in the same place, or the two sets disagree.

## Framing close to the ground

1. Duplicate an object near the middle of the shot and press **Zoom To** on the copy. The camera faces north, about 45° down.
2. Scroll to set the distance. Drag up on the globe to lower the camera toward the horizon, down to raise it. A few pixels matter.
3. Delete the copy. This frees the camera (the readout changes from **RNG** to **AGL**), which a Camera view needs.
4. **Ctrl-drag** tilts a free camera. Use 5 pixels at a time.
5. Set the clock to the start, create the Camera view, then save.

Check the shot with the side panel closed if it will be shown that way: the picture is wider and shows more at each side.

## Loops

Set Playhead to **Loop**. Everything must be in the same place at the first and last moment, or out of shot. Turn on **Animate Timeline** in the only view, and the scene opens on the shot and starts to play.
