"""Read voice-over timing and validate the shot plan before launching Blender."""

import json
import math
import re
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def vector(value, size):
    return isinstance(value, list) and len(value) == size and all(map(number, value))


def cues_from_srt(path, fps, first_frame):
    def seconds(stamp):
        h, m, s = re.split(":", stamp.replace(",", "."))
        return int(h) * 3600 + int(m) * 60 + float(s)

    require(number(fps) and fps > 0, "FPS must be positive")
    content = Path(path).read_text(encoding="utf-8-sig").strip()
    cues = []
    for i, block in enumerate(re.split(r"\n\s*\n", content), 1):
        match = re.fullmatch(
            r"(?:\d+\s*\n)?(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*"
            r"(\d{2}:\d{2}:\d{2}[,.]\d{3})[^\n]*\n(.+)", block.strip(), re.S,
        )
        require(match is not None, f"Invalid SRT cue {i}")
        start, end = map(seconds, match.group(1, 2))
        require(end > start, f"SRT cue {i} has nonpositive duration")
        cues.append(dict(id=f"vo{i:03}", text=match[3].strip(), start_s=start, end_s=end,
                         start=first_frame + math.floor(start * fps + 1e-8),
                         end=first_frame + math.ceil(end * fps - 1e-8)))
    return cues


def validate(plan):
    fps, shots = plan["fps"], plan["shots"]
    require(number(fps) and fps > 0, "Plan FPS must be positive")
    step = plan.get("sample_step", 1)
    require(step in (0.25, 0.5, 1), "sample_step must be 0.25, 0.5, or 1 frame")
    require(isinstance(shots, list) and shots, "Add at least one shot")
    last_end, shot_ids = -math.inf, set()
    for shot in shots:
        sid, start, end = (shot[k] for k in ("id", "start", "end"))
        require(isinstance(sid, str) and re.fullmatch(r"[\w.-]+", sid) and sid not in shot_ids,
                f"Invalid or duplicate shot ID {sid!r}")
        shot_ids.add(sid)
        require(type(start) is int and type(end) is int and start >= last_end and end > start,
                f"{sid} requires ordered, nonoverlapping integer ranges [start, end)")
        last_end = end
        for field in ("voice_over", "story_change", "emotion", "observable_action", "viewer_focus",
                      "framing", "camera_reason", "continuity", "sound"):
            require(isinstance(shot.get(field), str) and shot[field].strip(), f"{sid} needs {field}")
        beats = shot["beats"]
        require(isinstance(beats, list) and beats, f"{sid} needs at least one named beat")
        names = set()
        for beat in beats:
            name, frame = beat["name"], beat["frame"]
            require(isinstance(name, str) and name.strip() and name not in names, f"{sid} has an invalid beat name")
            require(type(frame) is int and start <= frame < end, f"{sid}/{name} is outside its shot")
            names.add(name)
        for check in shot.get("checks", []):
            kind = check["kind"]
            require(kind in {"framing", "contact", "plant"}, f"{sid} has unknown check {kind}")
            require(isinstance(check.get("label"), str) and check["label"].strip(), f"{sid} needs a check label")
            a, b = check["frames"]
            require(number(a) and number(b) and start <= a <= b < end, f"{sid} has a check outside its shot")
            for field in ("anchor", "target") if kind == "contact" else ("anchor",):
                anchor = check[field]
                require(isinstance(anchor.get("object"), str) and anchor["object"], f"{sid} needs an object anchor")
                require(vector(anchor.get("offset", [0, 0, 0]), 3), f"{sid} has a bad anchor offset")
                require(anchor.get("head_tail", "head") in {"head", "tail"}, f"{sid} has a bad bone endpoint")
            limit = check.get("tolerance", 0.05)
            require(number(limit) and limit >= 0, f"{sid} has a bad tolerance")
            require(check.get("mode", "all") in {"all", "any"}, f"{sid} check mode must be 'all' or 'any'")
            if kind == "framing":
                require(limit < 0.5, f"{sid} framing margin must be below 0.5")
        keys = shot.get("camera_keys", [])
        if keys:
            require(keys[0]["frame"] == start, f"{sid} camera keys must start on the cut")
        for key in keys:
            require(type(key["frame"]) is int and start <= key["frame"] < end, f"{sid} camera key is outside its shot")
            require(vector(key.get("location"), 3) and vector(key.get("look_at"), 3)
                    and key["location"] != key["look_at"], f"{sid} camera key needs a location and distinct look_at")
            require(number(key.get("lens")) and key["lens"] > 0, f"{sid} needs a positive camera lens")
        require(all(a["frame"] < b["frame"] for a, b in zip(keys, keys[1:])), f"{sid} camera keys must be ordered")
        for pose in shot.get("pose_keys", []):
            require(number(pose["frame"]) and start <= pose["frame"] < end, f"{sid} pose key is outside its shot")
            size = 4 if pose["channel"] == "rotation_quaternion" else 3
            require(pose["channel"] in {"location", "rotation_euler", "rotation_quaternion"} and vector(pose.get("value"), size),
                    f"{sid} pose value must match its channel")
            require(size != 4 or any(pose["value"]), f"{sid} quaternion cannot be zero")
            require(all(isinstance(pose.get(k), str) and pose[k] for k in ("rig", "bone")), f"{sid} pose needs a rig and bone")
        for reach in shot.get("reaches", []):
            check = next((c for c in shot.get("checks", []) if c["label"] == reach["check"]), None)
            require(check and check["kind"] == "contact" and check["anchor"].get("bone"), f"{sid} reach needs a bone contact check")
            a, peak, b = reach["frames"]
            require(all(type(f) is int for f in (a, peak, b)) and start <= a < peak < b < end,
                    f"{sid} reach needs start, peak, and end frames inside the shot")
            bones = reach["bones"]
            require(isinstance(bones, list) and bones and all(isinstance(n, str) and n for n in bones)
                    and len(bones) == len(set(bones)), f"{sid} reach needs unique FK bones")
            limit = reach.get("max_degrees", 25)
            require(number(limit) and 0 < limit <= 90, f"{sid} reach needs a rotation limit in (0, 90] degrees")
    return plan
