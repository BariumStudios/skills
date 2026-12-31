"""Write draft.czml: Lindbergh's flight from New York to Paris, 20-21 May 1927."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "skills/barium-scenes/scripts"))
from prepare_czml import great_circle, parse_time, to_degrees, to_vector  # noqa: E402


def utc(day, clock):
    return f"1927-05-{day}T{clock}:00Z"


END = utc(21, "23:22")
ST_JOHNS = (utc(20, "23:15"), -52.71, 47.57, 250)
IRELAND = (utc(21, "15:52"), -10.30, 52.05, 60)


def over_the_ocean(time, height):
    """A point on the great circle from St. John's to Ireland."""
    start, stop = parse_time(ST_JOHNS[0]), parse_time(IRELAND[0])
    share = (parse_time(time) - start) / (stop - start)
    lon, lat = to_degrees(great_circle(to_vector(*ST_JOHNS[1:3]), to_vector(*IRELAND[1:3]), share))
    return time, round(lon, 4), round(lat, 4), height


# time, longitude, latitude, height in metres
WAYPOINTS = [
    (utc(20, "11:52"), -73.6129, 40.7386, 30),   # 0 Roosevelt Field
    (utc(20, "15:52"), -66.30, 44.20, 60),       # 1 Nova Scotia
    (utc(20, "19:52"), -60.40, 46.60, 180),      # 2 Cape Breton
    ST_JOHNS,                                    # 3
    over_the_ocean(utc(21, "00:52"), 3050),      # 4
    over_the_ocean(utc(21, "05:52"), 3050),      # 5
    over_the_ocean(utc(21, "08:52"), 450),       # 6
    over_the_ocean(utc(21, "14:52"), 60),        # 7
    IRELAND,                                     # 8
    (utc(21, "19:30"), -1.62, 49.65, 450),       # 9 Cherbourg
    (utc(21, "21:22"), 2.4413, 48.9694, 70),     # 10 Le Bourget
    (END, 2.4413, 48.9694, 70),                  # parked, so the arrival is seen
]

# name, caption, waypoint, event log text
MOMENTS = [
    ("Takeoff", "Takeoff: Roosevelt Field", 0,
     "7:52 am in New York. Lindbergh lifts off from Roosevelt Field with 450 gallons of fuel, clearing the telephone wires by about 20 feet."),
    ("Nova Scotia", "Nova Scotia, 4 hours in", 1,
     "Four hours in, Nova Scotia comes up about 6 miles off his planned course. Exact place estimated."),
    ("St. John's", "St. John's: last land", 3,
     "He passes St. John's, Newfoundland, and heads out over the open Atlantic as night falls. Time and place estimated."),
    ("Ice", "Ice in a thunderhead", 4,
     "At about 10,000 feet he flies into a thunderhead, picks up ice and turns back out. Position estimated."),
    ("Halfway", "18 hours in: halfway", 5,
     "Eighteen hours after takeoff, still in the dark. Position estimated."),
    ("Fog", "Fog, and seeing things", 6,
     "Hours of fog. He keeps nodding off with his eyes open and starts to hallucinate. Position estimated."),
    ("Fishing boats", "Fishing boats!", 7,
     "The first sign of land: small fishing boats. He circles low and shouts for directions, but nobody answers. Time and position estimated."),
    ("Ireland", "Ireland: Dingle Bay", 8,
     "Landfall in south-west Ireland, less than 3 miles off course and ahead of schedule. Time estimated."),
    ("Cherbourg", "Cherbourg at sunset", 9,
     "He reaches the French coast at Cherbourg around sunset, with about 200 miles to go. Time estimated."),
    ("Le Bourget", "Paris! 33 h 30 min", 10,
     "10:22 pm in Paris. He lands at Le Bourget after 33 hours 30 minutes in the air."),
]

GOLD, CYAN = [255, 200, 40, 255], [0, 220, 255, 255]
WHITE, RED, BLACK = [255, 255, 255, 255], [200, 40, 40, 255], [0, 0, 0, 255]

packets = [
    {"id": "document", "name": "Lindbergh 1927", "version": "1.0"},
    {"id": "plane", "name": "Spirit of St. Louis",
     "position": {"cartographicDegrees": [value for point in WAYPOINTS for value in point]},
     "orientation": {"velocityReference": "#position"},
     "point": {"pixelSize": 14, "color": {"rgba": GOLD}, "outlineColor": {"rgba": BLACK}, "outlineWidth": 2},
     "path": {"width": 6, "leadTime": 0, "trailTime": 140000,
              "material": {"polylineGlow": {"glowPower": 0.25, "color": {"rgba": CYAN}}}}},
]

# Each moment is a pin that stays, and a caption that gives way to the next one.
for number, (name, caption, waypoint, story) in enumerate(MOMENTS):
    start, lon, lat, _ = WAYPOINTS[waypoint]
    following = MOMENTS[number + 1:number + 2]
    stop = WAYPOINTS[following[0][2]][0] if following else END
    place = {"cartographicDegrees": [lon, lat, 0]}
    packets.append({
        "id": f"pin-{number}", "name": f"{name} pin", "availability": f"{start}/{END}", "position": place,
        "point": {"pixelSize": 9, "color": {"rgba": WHITE}, "outlineColor": {"rgba": RED}, "outlineWidth": 3,
                  "heightReference": "CLAMP_TO_GROUND"}})
    packets.append({
        "id": f"cap-{number}", "name": name, "description": story,
        "availability": f"{start}/{stop}", "position": place,
        "label": {"text": caption, "font": "bold 20px sans-serif", "style": "FILL_AND_OUTLINE",
                  "fillColor": {"rgba": WHITE}, "outlineColor": {"rgba": BLACK}, "outlineWidth": 4,
                  "pixelOffset": {"cartesian2": [0, -30]}, "heightReference": "CLAMP_TO_GROUND"}})

(HERE / "draft.czml").write_text(json.dumps(packets, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Wrote draft.czml: {len(packets) - 1} objects")
