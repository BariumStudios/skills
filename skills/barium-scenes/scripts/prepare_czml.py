#!/usr/bin/env python3
"""Make a CZML file safe to import into, and save from, Barium.

    python3 prepare_czml.py draft.czml scene.czml [--max-sag 50] [--playback 60] [--new-ids]

Fixes: ids become UUIDs, long or curved motion gets extra samples, and a
missing clock, name or availability is filled in. Warns about anything Barium
shows on import but drops on save. Exits 1, writing nothing, on an error.
The UUIDs are random, and kept in scene.ids.json beside the output so that running
again gives the same ones. Standard library only.
"""
import argparse
import json
import math
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

RADIUS = 6_371_000.0
KEPT = {"point", "label", "billboard", "model", "path", "polyline", "polygon", "rectangle",
        "ellipse", "wall", "box", "cylinder", "ellipsoid"}
DROPPED = {"corridor", "polylineVolume", "plane", "tileset"}
PATH_MATERIALS = {"solidColor", "polylineGlow", "polylineDash", "polylineOutline", "polylineArrow"}
MAX_BYTES = 15_000_000
MIN_SECONDS_ON_SCREEN = 1.5
MANY_BRIEF = 5  # above this, one warning for all of them

errors, warnings, fixes, movers = [], [], [], []


def parse_time(text):
    moment = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def iso(moment):
    text = moment.astimezone(timezone.utc).isoformat(timespec="milliseconds")
    return text.replace("+00:00", "Z").replace(".000Z", "Z")


def to_vector(lon, lat):
    lon, lat = math.radians(lon), math.radians(lat)
    return (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))


def to_degrees(v):
    return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))


def unit(v):
    size = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / size for c in v)


def angle(a, b):
    cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return math.atan2(math.sqrt(sum(c * c for c in cross)), sum(x * y for x, y in zip(a, b)))


def great_circle(a, b, f):
    arc = angle(a, b)
    if arc < 1e-9:
        return a
    s = math.sin(arc)
    return unit(tuple((math.sin((1 - f) * arc) * x + math.sin(f * arc) * y) / s for x, y in zip(a, b)))


def curve(p0, p1, p2, p3, t0, t1, t2, t3, f):
    """Cubic through p1 and p2 whose slopes respect uneven time steps."""
    span = t2 - t1
    m1 = (p2 - p0) / (t2 - t0) * span if t2 != t0 else 0.0
    m2 = (p3 - p1) / (t3 - t1) * span if t3 != t1 else 0.0
    return ((2 * f**3 - 3 * f**2 + 1) * p1 + (f**3 - 2 * f**2 + f) * m1
            + (-2 * f**3 + 3 * f**2) * p2 + (f**3 - f**2) * m2)


def densify(samples, smooth, max_sag):
    """samples: [(seconds, lon, lat, height)]. Barium joins samples with straight chords."""
    # A chord of arc A sags R*A^2/8 below the surface
    step = math.sqrt(8 * max_sag / RADIUS)
    vectors = [to_vector(s[1], s[2]) for s in samples]
    out = [samples[0]]
    for i in range(len(samples) - 1):
        a, b, arc = samples[i], samples[i + 1], angle(vectors[i], vectors[i + 1])
        still = arc < 1e-9 and a[3] == b[3]
        pieces = max(math.ceil(arc / step), 1 if still or not smooth else 12)
        before, after = max(i - 1, 0), min(i + 2, len(samples) - 1)
        times = [samples[k][0] for k in (before, i, i + 1, after)]
        for k in range(1, pieces):
            f = k / pieces
            if smooth:
                v = unit(tuple(curve(*(vectors[j][c] for j in (before, i, i + 1, after)), *times, f)
                               for c in range(3)))
                height = curve(*(samples[j][3] for j in (before, i, i + 1, after)), *times, f)
            else:
                v = great_circle(vectors[i], vectors[i + 1], f)
                height = a[3] + (b[3] - a[3]) * f
            lon, lat = to_degrees(v)
            out.append((round(a[0] + (b[0] - a[0]) * f, 3), round(lon, 7), round(lat, 7), round(height, 2)))
        out.append(b)
    return out


def is_dynamic(value):
    """Whether a property value changes over time: intervals, or numbers led by an epoch."""
    if isinstance(value, list):
        return any(isinstance(v, dict) and "interval" in v for v in value)
    return isinstance(value, dict) and ("epoch" in value or "interval" in value)


def dynamic_fields(graphic, prefix):
    for key, value in graphic.items():
        if is_dynamic(value):
            yield f"{prefix}.{key}"
        elif isinstance(value, dict):
            yield from dynamic_fields(value, f"{prefix}.{key}")


def references(value):
    if isinstance(value, dict):
        return "reference" in value or "references" in value or any(references(v) for v in value.values())
    return isinstance(value, list) and any(references(v) for v in value)


def check_coordinates(who, values, width):
    lon, lat = width - 3, width - 2
    for i in range(0, len(values), width):
        if abs(values[i + lat]) > 90 or abs(values[i + lon]) > 360:
            errors.append(f"{who}: longitude {values[i + lon]}, latitude {values[i + lat]} is not on the globe. "
                          "The order is longitude, latitude, height.")
            return


def read_position(packet, who, max_sag):
    """Checks and rewrites the position. Returns (start, stop, [(lon, lat, height)])."""
    position = packet.get("position")
    if position is None:
        return None, None, []
    if isinstance(position, list) or "interval" in position:
        errors.append(f"{who}: position in intervals is lost on save. Use one object per place, with availability.")
        return None, None, []
    if "reference" in position:
        errors.append(f"{who}: position by reference is lost on save. Copy the positions instead.")
        return None, None, []
    values = position.get("cartographicDegrees")
    if values is None:
        warnings.append(f"{who}: position is not cartographicDegrees, so it was not checked.")
        return None, None, []
    if len(values) == 3:
        check_coordinates(who, values, 3)
        return None, None, [tuple(values)]
    if not values or len(values) % 4:
        errors.append(f"{who}: cartographicDegrees must be 3 numbers, or groups of time, longitude, latitude, height.")
        return None, None, []

    check_coordinates(who, values, 4)
    rows = [values[i:i + 4] for i in range(0, len(values), 4)]
    try:
        if isinstance(rows[0][0], str):
            epoch = parse_time(rows[0][0])
            rows = [[(parse_time(r[0]) - epoch).total_seconds(), *r[1:]] for r in rows]
        elif "epoch" in position:
            epoch = parse_time(position["epoch"])
        else:
            errors.append(f"{who}: times are in seconds but there is no epoch.")
            return None, None, []
    except (ValueError, TypeError, AttributeError) as problem:
        errors.append(f"{who}: cannot read a time ({problem}).")
        return None, None, []
    if any(b[0] <= a[0] for a, b in zip(rows, rows[1:])):
        errors.append(f"{who}: position times must increase.")
        return None, None, []

    smooth = position.pop("interpolationAlgorithm", "LINEAR").upper() != "LINEAR"
    position.pop("interpolationDegree", None)
    speeds = leg_speeds(rows)
    if speeds:
        movers.append((who, min(speeds), max(speeds)))
    dense = densify([tuple(r) for r in rows], smooth and len(rows) > 2, max_sag)
    if len(dense) != len(rows):
        fixes.append(f"{who}: {len(rows)} positions became {len(dense)}"
                     + (", keeping its curve" if smooth else ", following the Earth's surface"))
    position["epoch"] = iso(epoch)
    position["cartographicDegrees"] = [n for row in dense for n in row]
    return (epoch + timedelta(seconds=rows[0][0]), epoch + timedelta(seconds=rows[-1][0]),
            [r[1:] for r in rows])


def read_availability(packet, who):
    value = packet.get("availability")
    if value is None:
        return None, None
    try:
        spans = [[parse_time(t) for t in v.split("/")] for v in (value if isinstance(value, list) else [value])]
        if any(stop <= start for start, stop in spans):
            errors.append(f"{who}: availability must end after it starts.")
        return min(s[0] for s in spans), max(s[1] for s in spans)
    except (ValueError, AttributeError) as problem:
        errors.append(f"{who}: cannot read availability ({problem}).")
        return None, None


def check_graphics(packet, who):
    for key in DROPPED & packet.keys():
        warnings.append(f"{who}: {key} disappears when a saved scene is reopened.")
    if not KEPT & packet.keys():
        warnings.append(f"{who}: has nothing Barium can draw.")
    for key in KEPT & packet.keys():
        graphic = packet[key]
        if not isinstance(graphic, dict):
            warnings.append(f"{who}: {key} in intervals is not kept on save.")
            continue
        for field in dynamic_fields(graphic, key):
            warnings.append(f"{who}: {field} changes over time, which is lost on save. "
                            "Use one object per state, with availability.")
        if references(graphic):
            warnings.append(f"{who}: {key} refers to another object, which is lost on save.")
        material = graphic.get("material")
        if isinstance(material, dict) and key != "path" and "solidColor" not in material:
            warnings.append(f"{who}: the {next(iter(material), '?')} material on a {key} comes back plain after a save.")
        elif isinstance(material, dict) and key == "path" and not PATH_MATERIALS & material.keys():
            warnings.append(f"{who}: this path material is not kept on save.")
        if key in ("polygon", "rectangle", "ellipse") and graphic.get("height") == 0 and "extrudedHeight" not in graphic:
            warnings.append(f"{who}: height 0 is sea level and hides under terrain. Leave height out to drape it.")
        position = packet.get("position")
        if key == "path" and isinstance(position, dict) and len(position.get("cartographicDegrees", [])) == 3:
            warnings.append(f"{who}: has a path but does not move.")


def rename_references(value, ids):
    if isinstance(value, dict):
        return {k: (swap(v, ids) if k in ("reference", "velocityReference") and isinstance(v, str)
                    else [swap(x, ids) for x in v] if k == "references" else rename_references(v, ids))
                for k, v in value.items()}
    return [rename_references(v, ids) for v in value] if isinstance(value, list) else value


def swap(reference, ids):
    target, hash_mark, prop = reference.partition("#")
    return ids.get(target, target) + hash_mark + prop


def load_ids(path):
    """The UUIDs given out by earlier runs for the same output file."""
    try:
        with open(path, encoding="utf-8") as handle:
            return {str(old): str(uuid.UUID(new)) for old, new in json.load(handle).items()}
    except FileNotFoundError:
        return {}
    except (ValueError, AttributeError) as problem:
        sys.exit(f"ERROR   cannot read {path} ({problem}). Views and widgets already made need the ids in it.")


def make_uuid(known, old):
    """Every scene needs its own ids, so they are random, not derived from names."""
    try:
        return str(uuid.UUID(old))
    except ValueError:
        return known.setdefault(old, str(uuid.uuid4()))


def overview(places):
    """A point and range that take in every place."""
    vectors = [to_vector(p[0], p[1]) for p in places]
    centre = unit(tuple(sum(v[c] for v in vectors) for c in range(3)))
    reach = max(angle(centre, v) for v in vectors) * RADIUS * 2
    lon, lat = to_degrees(centre)
    return round(lon, 4), round(lat, 4), int(max(reach, max(p[2] for p in places) * 2, 2000))


def leg_speeds(rows):
    """km/h between neighbouring samples, leaving out the times it stands still."""
    speeds = []
    for a, b in zip(rows, rows[1:]):
        ground = angle(to_vector(a[1], a[2]), to_vector(b[1], b[2])) * RADIUS
        if ground > 1:
            speeds.append(math.hypot(ground, b[3] - a[3]) / (b[0] - a[0]) * 3.6)
    return speeds


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source")
    parser.add_argument("target")
    parser.add_argument("--max-sag", type=float, default=50, help="metres a straight stretch may dip (default 50)")
    parser.add_argument("--playback", type=float, default=60, help="seconds of playback to aim for (default 60)")
    parser.add_argument("--new-ids", action="store_true", help="give every object a new id, for a second scene")
    options = parser.parse_args()
    ids_path = os.path.splitext(options.target)[0] + ".ids.json"
    known = {} if options.new_ids else load_ids(ids_path)

    with open(options.source, encoding="utf-8") as handle:
        try:
            packets = json.load(handle)
        except json.JSONDecodeError as problem:
            sys.exit(f"ERROR   not valid JSON: {problem}")
    if not isinstance(packets, list) or not all(isinstance(p, dict) for p in packets):
        sys.exit("ERROR   CZML is a list of objects.")
    if not packets or packets[0].get("id") != "document":
        packets.insert(0, {"id": "document", "version": "1.0"})
        fixes.append("added the document packet")
    document, objects = packets[0], packets[1:]
    document.setdefault("version", "1.0")
    if not document.get("name"):
        document["name"] = "Imported scene"
        warnings.append("the document has no name, so the folder is called 'Imported scene'.")

    ids, spans, places = {}, [], []
    for index, packet in enumerate(objects, 1):
        old = str(packet.get("id") or f"object-{index}")
        if old in ids:
            errors.append(f"two objects share the id '{old}'.")
        ids[old] = make_uuid(known, old)
        packet.setdefault("name", old)
    changed = sum(old != new for old, new in ids.items())
    if changed:
        fixes.append(f"gave {changed} object(s) a UUID in place of a readable id")

    names = [p["name"] for p in objects]
    for name in sorted({n for n in names if names.count(n) > 1}):
        warnings.append(f"{names.count(name)} objects are called '{name}', so you cannot tell them apart in a dropdown.")

    for index, packet in enumerate(objects, 1):
        who = packet["name"]
        moves_from, moves_to, spots = read_position(packet, who, options.max_sag)
        start, stop = read_availability(packet, who)
        if moves_from and moves_to and moves_to > moves_from:
            if start is None:
                start, stop = moves_from, moves_to
                packet["availability"] = f"{iso(start)}/{iso(stop)}"
                fixes.append(f"{who}: availability set to the time it moves")
            elif start < moves_from or stop > moves_to:
                warnings.append(f"{who}: available when it has no position, and invisible then. Repeat its first or "
                                "last position at the ends (extrapolation settings are lost on save).")
        check_graphics(packet, who)
        if "viewFrom" in packet:
            warnings.append(f"{who}: viewFrom is lost on save. Use a Range view to stand further back.")
        for key, value in (packet.get("properties") or {}).items():
            if not (isinstance(value, dict) and "epoch" in value and "number" in value):
                warnings.append(f"{who}: properties.{key} is not a number over time, so it is lost on save.")
        for key in ("polygon", "polyline", "wall"):
            line = (packet.get(key) or {}).get("positions") if isinstance(packet.get(key), dict) else None
            line = line.get("cartographicDegrees") if isinstance(line, dict) else None
            if line and len(line) % 3 == 0 and all(isinstance(n, (int, float)) for n in line):
                check_coordinates(who, line, 3)
                spots += [tuple(line[i:i + 3]) for i in range(0, len(line), 3)]
        places += spots
        if start and stop:
            spans.append((start, stop, who))
        packet["id"] = ids[str(packet.get("id") or f"object-{index}")]
        if packet.get("parent") in ids:
            packet["parent"] = ids[packet["parent"]]

    first = min((s[0] for s in spans), default=None)
    last = max((s[1] for s in spans), default=None)
    if first and "clock" not in document:
        speed = max(1, round((last - first).total_seconds() / options.playback))
        document["clock"] = {"interval": f"{iso(first)}/{iso(last)}", "currentTime": iso(first), "multiplier": speed}
        fixes.append(f"added a clock at {speed}x, about {options.playback:g} s of playback")

    speed = (document.get("clock") or {}).get("multiplier") or 1
    brief = [(who, (stop - start).total_seconds() / speed) for start, stop, who in spans
             if 0 < (stop - start).total_seconds() / speed < MIN_SECONDS_ON_SCREEN]
    if len(brief) > MANY_BRIEF:
        warnings.append(f"{len(brief)} objects are on screen for under {MIN_SECONDS_ON_SCREEN} s at {speed:g}x, such as "
                        f"{brief[0][0]}. Give the scene several views with slower speeds, or give the objects longer.")
    else:
        warnings.extend(f"{who}: on screen for only {shown:.1f} s at {speed:g}x. Give it longer, or leave it to "
                        "the event log." for who, shown in brief)

    text = json.dumps([document, *(rename_references(p, ids) for p in objects)], ensure_ascii=False,
                      separators=(",", ":"))
    if len(text.encode()) > MAX_BYTES:
        errors.append("the file is over Barium's 15 MB limit. Thin the positions or raise --max-sag.")

    for label, lines in (("ERROR  ", errors), ("WARNING", warnings), ("fixed  ", fixes)):
        for line in lines:
            print(label, line)
    if errors:
        sys.exit("\nNothing written. Fix the errors and run again.")
    with open(options.target, "w", encoding="utf-8") as handle:
        handle.write(text)
    if known:
        with open(ids_path, "w", encoding="utf-8") as handle:
            json.dump(known, handle, indent=1)

    print(f"\nWrote {options.target}: folder '{document['name']}', {len(objects)} object(s)")
    if first:
        print(f"Scene time      {iso(first)} to {iso(last)}, {document['clock'].get('multiplier', 1)}x")
        whole = [who for start, stop, who in spans if start == first and stop == last]
        print("Set from Object " + (whole[0] if whole else "no object spans the whole scene: type the dates, "
                                     "or add an object that does"))
    for who, slow, fast in movers:
        print(f"Speed           {who}: {slow:.0f} to {fast:.0f} km/h between your positions. "
              "Impossible for it? Then a time or place is wrong.")
    if places:
        lon, lat, reach = overview(places)
        print(f"Overview view   Range type: longitude {lon}, latitude {lat}, range {reach}")
    events = [p["name"] for p in objects if p.get("description") and p.get("availability")]
    if events:
        print("Event log       " + " | ".join(events))


if __name__ == "__main__":
    main()
