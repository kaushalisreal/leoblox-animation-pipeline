"""Runs inside Blender. Source scenes are opened with automatic script execution disabled."""

import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from leoblox.plan import load, require, validate, write


def set_frame(scene, frame):
    floor = math.floor(frame)
    scene.frame_set(floor, subframe=frame - floor)


def properties(owner, *names):
    return {name: getattr(owner, name) for name in names if hasattr(owner, name)}


def node_graph(tree, visited=frozenset()):
    if tree is None:
        return None
    if tree.name in visited:
        return tree.name
    nodes = {}
    for node in tree.nodes:
        sockets = {}
        for socket in (*node.inputs, *node.outputs):
            value = getattr(socket, "default_value", None)
            if isinstance(value, (float, int, str, bool)):
                sockets[("output/" if socket.is_output else "input/") + socket.identifier] = value
            elif value is not None and hasattr(value, "__iter__"):
                sockets[("output/" if socket.is_output else "input/") + socket.identifier] = list(value)
        nodes[node.name] = dict(type=node.bl_idname, mute=node.mute, sockets=sockets)
        if getattr(node, "image", None):
            nodes[node.name]["image"] = node.image.name
        if getattr(node, "node_tree", None):
            nodes[node.name]["group"] = node_graph(node.node_tree, visited | {tree.name})
    return dict(name=tree.name, nodes=nodes, links=sorted([link.from_node.name, link.from_socket.identifier,
                                                           link.to_node.name, link.to_socket.identifier]
                                                          for link in tree.links))


def look(scene):
    original = scene.frame_current + scene.frame_subframe
    samples = {}
    # Frame-by-frame evaluated lighting, including animated source lights.
    for frame in range(scene.frame_start, scene.frame_end + 1):
        set_frame(scene, frame)
        dg = bpy.context.evaluated_depsgraph_get()
        lights = {}
        for obj in scene.objects:
            if obj.type != "LIGHT":
                continue
            evaluated = obj.evaluated_get(dg)
            light = evaluated.data
            lights[obj.name] = dict(
                matrix=[list(row) for row in evaluated.matrix_world], color=list(light.color),
                hide_render=evaluated.hide_render,
                settings=properties(light, "type", "energy", "use_shadow", "shadow_soft_size", "angle",
                                    "size", "size_y", "shape", "spot_size", "spot_blend", "diffuse_factor",
                                    "specular_factor", "volume_factor", "transmission_factor"),
            )
        samples[str(frame)] = lights
    set_frame(scene, original)
    return dict(render=properties(scene.render, "engine", "resolution_x", "resolution_y", "resolution_percentage",
                                  "film_transparent", "fps", "fps_base", "use_motion_blur", "use_compositing"),
                eevee=properties(scene.eevee, "taa_render_samples", "use_raytracing"),
                view=properties(scene.view_settings, "view_transform", "look", "exposure", "gamma"),
                world=node_graph(scene.world.node_tree) if scene.world else None,
                compositor=node_graph(getattr(scene, "compositing_node_group", None)),
                materials={m.name: node_graph(m.node_tree) for m in bpy.data.materials if m.users},
                light_samples=samples)


def markers(scene):
    return sorted((m for m in scene.timeline_markers if m.camera), key=lambda m: m.frame)


def inventory(scene):
    return dict(scene=scene.name, bounds=[scene.frame_start, scene.frame_end],
                fps=scene.render.fps / scene.render.fps_base,
                cameras=[dict(frame=m.frame, name=m.name, camera=m.camera.name) for m in markers(scene)],
                rigs={obj.name: [b.name for b in obj.pose.bones] for obj in scene.objects if obj.type == "ARMATURE"},
                objects={obj.name: obj.type for obj in scene.objects},
                external_libraries=[lib.filepath for lib in bpy.data.libraries if not lib.packed_file],
                missing_images=[im.name for im in bpy.data.images if im.source == "FILE" and im.users
                                and im.filepath and not im.packed_file
                                and not Path(bpy.path.abspath(im.filepath, library=im.library)).exists()],
                look=look(scene))


def camera_at(scene, frame):
    prior = [m.camera for m in markers(scene) if m.frame <= frame]
    camera = prior[-1] if prior else scene.camera
    require(camera is not None, f"No active camera at frame {frame}")
    return camera


def resolve(scene, dg, spec):
    obj = scene.objects[spec["object"]].evaluated_get(dg)
    offset = Vector(spec.get("offset", (0, 0, 0)))
    if "bone" in spec:
        bone = obj.pose.bones[spec["bone"]]
        pos = getattr(bone, spec.get("head_tail", "head")) + bone.matrix.to_3x3() @ offset
        return obj.matrix_world @ pos
    return obj.matrix_world @ offset


def nearest_surface(obj, point):
    mesh = obj.to_mesh()
    try:
        vertices = [obj.matrix_world @ v.co for v in mesh.vertices]
        faces = [tuple(poly.vertices) for poly in mesh.polygons]
        require(faces, f"{obj.name} has no evaluated mesh faces")
        return BVHTree.FromPolygons(vertices, faces).find_nearest(point)
    finally:
        obj.to_mesh_clear()


def occluder(scene, dg, camera, point, ignore):
    origin = camera.matrix_world.translation
    ray = point - origin
    if ray.length < 0.005:
        return None
    direction = ray.normalized()
    for _ in range(128):
        distance = (point - origin).dot(direction) - 0.005
        if distance <= 0:
            return None
        hit, location, _, _, obj, _ = scene.ray_cast(dg, origin, direction, distance=distance)
        if not hit:
            return None
        if obj.name not in ignore and not obj.hide_render:
            return obj.name
        origin = location + direction * 0.001
    return "raycast limit reached"


def sample_frames(first, last, step):
    return sorted({round(first + i * step, 6) for i in range(math.floor((last - first) / step) + 1)} | {last})


def run_check(scene, check, step):
    kind = check["kind"]
    limit = check.get("tolerance", 0.05)
    samples, start_point = [], None
    for frame in sample_frames(*check["frames"], step):
        set_frame(scene, frame)
        dg = bpy.context.evaluated_depsgraph_get()
        point = resolve(scene, dg, check["anchor"])
        if kind == "framing":
            camera = camera_at(scene, frame).evaluated_get(dg)
            p = world_to_camera_view(scene, camera, point)
            inside = p.z > 0 and limit <= p.x <= 1 - limit and limit <= p.y <= 1 - limit
            blocker = None
            if inside and check.get("occlusion"):
                ignore = set(check.get("ignore", [])) | {check["anchor"]["object"]}
                blocker = occluder(scene, dg, camera, point, ignore)
            samples.append(dict(frame=frame, screen=[round(p.x, 4), round(p.y, 4)], camera=camera.name,
                                occluder=blocker, passed=inside and blocker is None))
            continue
        if kind == "contact":
            target = check["target"]
            if check.get("surface", False):
                distance = nearest_surface(scene.objects[target["object"]].evaluated_get(dg), point)[3]
            else:
                distance = (point - resolve(scene, dg, target)).length
        else:
            start_point = point.copy() if start_point is None else start_point
            distance = (point - start_point).length
        samples.append(dict(frame=frame, distance=round(distance, 6), passed=distance <= limit))
    passed = any(s["passed"] for s in samples) if check.get("mode") == "any" else all(s["passed"] for s in samples)
    return dict(label=check["label"], kind=kind, tolerance=limit, passed=passed, samples=samples)


def audit(scene, plan, path):
    shots = []
    for shot in plan["shots"]:
        checks = [run_check(scene, c, plan.get("sample_step", 1)) for c in shot.get("checks", [])]
        shots.append(dict(id=shot["id"], checks=checks))
    report = dict(passed=all(c["passed"] for s in shots for c in s["checks"]),
                  checked=sum(len(s["checks"]) for s in shots), shots=shots)
    write(path, report)
    print(f"Audit: {report['checked']} checks, {'PASS' if report['passed'] else 'REVIEW REQUIRED'}", flush=True)
    return 0 if report["passed"] else 2


def add_camera(scene, shot):
    start, end = shot["start"], shot["end"]
    cuts = {m.frame: m for m in markers(scene)}
    require(start in cuts and (end in cuts or end == scene.frame_end + 1),
            f"{shot['id']} camera override needs existing cut markers at both boundaries (or the scene end)")
    require(all(not start < frame < end for frame in cuts), f"{shot['id']} crosses another camera cut")
    reference = cuts[start].camera
    data = reference.data.copy()
    data.animation_data_clear()
    camera = bpy.data.objects.new(f"Director {shot['id']}", data)
    scene.collection.objects.link(camera)
    camera.rotation_mode = "QUATERNION"
    previous = None
    for key in shot["camera_keys"]:
        camera.location = key["location"]
        rotation = (Vector(key["look_at"]) - camera.location).to_track_quat("-Z", "Y")
        if previous and rotation.dot(previous) < 0:
            rotation.negate()
        previous = rotation.copy()
        camera.rotation_quaternion = rotation
        for channel in ("location", "rotation_quaternion"):
            camera.keyframe_insert(channel, frame=key["frame"])
        data.lens = key["lens"]
        data.keyframe_insert("lens", frame=key["frame"])
    cuts[start].camera = camera


def fk_rotation(bone):
    if bone.rotation_mode == "QUATERNION":
        return "rotation_quaternion", bone.rotation_quaternion.copy(), bone.rotation_quaternion.copy()
    require(bone.rotation_mode != "AXIS_ANGLE", f"{bone.name} uses axis-angle rotation")
    return "rotation_euler", bone.rotation_euler.to_quaternion(), bone.rotation_euler.copy()


def solve_reach(scene, rig, check, spec, step):
    bones = [rig.pose.bones[name] for name in spec["bones"]]
    anchor_bone = rig.pose.bones[check["anchor"]["bone"]]
    require(all(bone == anchor_bone or bone in anchor_bone.parent_recursive for bone in bones),
            "Reach bones must drive the contact anchor")
    require(not any(not c.mute and c.influence > 0 and c.type == "IK" for bone in rig.pose.bones for c in bone.constraints),
            f"{rig.name} has active IK. Apply a reach through its existing IK controls instead.")
    require(not rig.animation_data or not any(not t.mute and t.strips for t in rig.animation_data.nla_tracks),
            f"{rig.name} has active NLA tracks. Bake the intended action before applying a reach.")
    first, peak, last = spec["frames"]
    max_angle = math.radians(spec.get("max_degrees", 25))
    keyframes = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for frame in sample_frames(first, last, step):
        set_frame(scene, frame)
        originals = [fk_rotation(bone) for bone in bones]
        start = resolve(scene, depsgraph, check["anchor"])
        target = check["target"]
        if check.get("surface"):
            target_pos = nearest_surface(scene.objects[target["object"]].evaluated_get(depsgraph), start)[0]
        else:
            target_pos = resolve(scene, depsgraph, target)
        weight = (frame - first) / (peak - first) if frame <= peak else (last - frame) / (last - peak)
        desired = start.lerp(target_pos, weight * weight * (3 - 2 * weight))
        angles = np.zeros((len(bones), 3))

        def apply(values):
            for bone, (channel, base, original), delta in zip(bones, originals, values):
                axis = Vector(delta)
                rotation = base @ Quaternion(axis, min(axis.length, max_angle)) if axis.length else base
                value = rotation if channel == "rotation_quaternion" else rotation.to_euler(bone.rotation_mode, original)
                setattr(bone, channel, value)
            bpy.context.view_layer.update()
            return resolve(scene, depsgraph, check["anchor"])

        for _ in range(9):
            position = apply(angles)
            error = desired - position
            if error.length < 0.0005:
                break
            derivatives = []
            for i in range(angles.size):
                probe = angles.copy()
                probe.flat[i] += 0.001
                derivatives.append(tuple((apply(probe) - position) / 0.001))
            jacobian = np.array(derivatives).T
            delta = jacobian.T @ np.linalg.solve(jacobian @ jacobian.T + np.eye(3) * 0.0001, np.array(error))
            angles += delta.clip(-0.1, 0.1).reshape(angles.shape)
            for angle in angles:
                length = np.linalg.norm(angle)
                if length > max_angle:
                    angle *= max_angle / length
        apply(angles)
        keyframes.extend((frame, bone, original[0], getattr(bone, original[0]).copy())
                         for bone, original in zip(bones, originals))
        for bone, (channel, _, original) in zip(bones, originals):
            setattr(bone, channel, original)
    for frame, bone, channel, value in keyframes:
        setattr(bone, channel, value)
        require(bone.keyframe_insert(channel, frame=frame, group=bone.name), f"Could not bake reach on {bone.name}")


def build(scene, plan, out):
    source = Path(bpy.data.filepath).resolve()
    require(out.resolve() != source and not out.exists(), "Choose a new .blend output")
    original_frame = scene.frame_current + scene.frame_subframe
    baseline = look(scene)
    for shot in plan["shots"]:
        if shot.get("camera_keys"):
            add_camera(scene, shot)
        for key in shot.get("pose_keys", []):
            set_frame(scene, key["frame"])
            rig = scene.objects[key["rig"]]
            bone = rig.pose.bones[key["bone"]]
            channel, value = key["channel"], key["value"]
            require(channel != "rotation_quaternion" or bone.rotation_mode == "QUATERNION", f"{bone.name} uses a different rotation mode")
            require(channel != "rotation_euler" or bone.rotation_mode not in {"AXIS_ANGLE", "QUATERNION"},
                    f"{bone.name} uses a different rotation mode")
            require(not rig.animation_data or not any(not t.mute and t.strips for t in rig.animation_data.nla_tracks),
                    f"{rig.name} has active NLA tracks. Bake its intended shot action before applying pose keys.")
            if channel == "rotation_quaternion":
                value = Quaternion(value).normalized()
                if value.dot(bone.rotation_quaternion) < 0:
                    value.negate()
            setattr(bone, channel, value)
            require(bone.keyframe_insert(channel, frame=key["frame"], group=bone.name), f"Could not key {bone.name}/{channel}")
        for reach in shot.get("reaches", []):
            check = next(c for c in shot["checks"] if c["label"] == reach["check"])
            rig = scene.objects[check["anchor"]["object"]]
            solve_reach(scene, rig, check, reach, plan.get("sample_step", 1))
    set_frame(scene, original_frame)
    after = look(scene)
    changed = [section for section in baseline if baseline[section] != after[section]]
    require(not changed, f"Look comparison changed {changed}. Inspect the rig's dependencies before building.")
    out.parent.mkdir(parents=True, exist_ok=True)
    require('FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=True), "Could not save work copy")


def preview(scene, plan, out, percent, motion):
    scene.render.resolution_percentage = percent
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    index = []
    for shot in plan["shots"]:
        folder = out / shot["id"]
        folder.mkdir(parents=True, exist_ok=True)
        frames = range(shot["start"], shot["end"]) if motion else sorted({b["frame"] for b in shot["beats"]})
        for i, frame in enumerate(frames):
            scene.frame_set(frame)
            scene.camera = camera_at(scene, frame)
            path = folder / f"frame_{i:05d}.png"
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            index.append(dict(shot=shot["id"], frame=frame, file=str(path.relative_to(out)),
                              beats=[b["name"] for b in shot["beats"] if b["frame"] == frame]))
    write(out / "index.json", index)


def main(args):
    command, output, *rest = args
    out = Path(output)
    scene = bpy.context.scene
    if command == "inspect":
        write(out, inventory(scene))
        return 0
    if command == "compare-look":
        baseline = load(rest[0])["look"]
        current = look(scene)
        changed = [k for k in current if baseline.get(k) != current[k]]
        write(out, dict(passed=not changed, changed=changed))
        return 2 if changed else 0
    plan = validate(load(rest[0]))
    if command == "preview" and len(rest) > 3:
        plan["shots"] = [shot for shot in plan["shots"] if shot["id"] == rest[3]]
        require(plan["shots"], f"Shot {rest[3]!r} is absent from the plan")
    require(math.isclose(plan["fps"], scene.render.fps / scene.render.fps_base, abs_tol=0.001),
            "Plan FPS does not match the Blender scene")
    require(all(scene.frame_start <= shot["start"] < shot["end"] <= scene.frame_end + 1 for shot in plan["shots"]),
            "A shot is outside the scene's saved frame range")
    if command == "audit":
        return audit(scene, plan, out)
    if command == "build":
        build(scene, plan, out)
    if command == "preview":
        preview(scene, plan, out, int(rest[1]), bool(int(rest[2])))
    return 0


if __name__ == "__main__":
    result = main(sys.argv[sys.argv.index("--") + 1:])
    if result:
        # Blender's --python-exit-code treats SystemExit as a script error.
        # Reports must be written before returning the review status to the CLI.
        import os
        sys.stdout.flush()
        os._exit(result)
