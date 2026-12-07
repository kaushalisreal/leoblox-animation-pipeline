"""Validate visual research and turn it into a shareable, linked review board."""

from urllib.parse import urlsplit

from .plan import require


def text_fields(item, fields, location):
    require(isinstance(item, dict), f"{location} must be an object")
    for field in fields:
        require(isinstance(item.get(field), str) and item[field].strip(), f"{location} needs {field}")


def validate_moodboard(board):
    text_fields(board, ("title", "story_intent", "look_reference"), "Moodboard")
    references = board.get("references")
    require(isinstance(references, list) and references, "Add at least one inspected visual reference")
    ids = set()
    for reference in references:
        text_fields(reference, ("id", "work", "source_url", "visual_url", "frame_or_image", "observation", "application"), "Reference")
        ref_id = reference["id"]
        require(ref_id not in ids, f"Duplicate reference ID {ref_id}")
        ids.add(ref_id)
        for field in ("source_url", "visual_url"):
            value = reference[field]
            parsed = urlsplit(value)
            require(parsed.scheme in {"http", "https"} and parsed.hostname and not any(c.isspace() or c in "<>" for c in value),
                    f"{ref_id} needs a valid HTTP(S) {field}")
    design = board["design"]
    text_fields(design, ("silhouette", "materials_and_color", "motion", "lighting", "staging"), "Original design")
    shots = board.get("shots")
    require(isinstance(shots, list) and shots, "Add at least one shot direction")
    shot_ids = set()
    for shot in shots:
        text_fields(shot, ("id", "story_beat", "camera", "performance", "review"), "Shot")
        sid = shot["id"]
        require(sid not in shot_ids, f"Duplicate shot ID {sid}")
        shot_ids.add(sid)
        refs = shot.get("references")
        require(isinstance(refs, list) and refs and all(isinstance(ref, str) and ref in ids for ref in refs),
                f"{sid} needs valid reference IDs")
    return board


def markdown_board(board):
    lines = [f'# {board["title"]}', "", board["story_intent"], "",
             f'**Graphics baseline** — `{board["look_reference"]}`', "", "## Visual references", ""]
    for reference in board["references"]:
        lines.extend([f'### {reference["work"]}', "", reference["frame_or_image"], "",
                      reference["observation"], "", reference["application"], "",
                      f'[Visual]({reference["visual_url"]}) · [Source]({reference["source_url"]})', ""])
    lines.extend(["## Original design", ""])
    for key, label in (("silhouette", "Silhouette"), ("materials_and_color", "Materials and color"),
                       ("motion", "Motion"), ("lighting", "Lighting"), ("staging", "Staging")):
        lines.append(f'- **{label}** — {board["design"][key]}')
    lines.extend(["", "## Shot direction", ""])
    for shot in board["shots"]:
        lines.extend([f'### {shot["id"]}', "", shot["story_beat"], "", shot["camera"], "", shot["performance"], "",
                      f'**Review** — {shot["review"]}', f'**References** — {", ".join(shot["references"])}', ""])
    return "\n".join(lines)
