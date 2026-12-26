"""Private coordinator state. Run preference edits serially from chat."""
import json
import os
import re
import shutil
import tempfile
from pathlib import Path


def home():
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share"))
    root = Path(os.environ.get("DESIGN_AGGREGATOR_HOME", base / "design-aggregator"))
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    return root.resolve()


def key(project):
    project = project.resolve()
    if home().is_relative_to(project):
        raise ValueError("Choose DESIGN_AGGREGATOR_HOME outside the project")
    return os.path.normcase(str(project))


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save(path, data):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(data), encoding="utf-8")
    pending.replace(path)


def inspect(project):
    data = read(home() / "history.json")
    local = data.get(key(project), {})
    return {"scope": local.get("scope"), "global": data.get("global", {}),
            "project": local.get("screens", {})}


def record(scope: str, project: Path, round_id: str, screen: str, choices: dict) -> None:
    if scope in ("one-time", "session"):
        return
    if scope not in ("project", "global") or not round_id or not screen:
        raise ValueError("Expected scope, round identity and screen type")
    path = home() / "history.json"
    data = read(path)
    local = data.setdefault(key(project), {"screens": {}})
    local["scope"] = scope
    screens = local["screens"] if scope == "project" else data.setdefault("global", {})
    evidence = screens.setdefault(screen, {}).setdefault(round_id, {})
    # Earlier rounds used bare category keys, so normalize them before edits.
    for field, (kind, value) in list(evidence.items()):
        if not field.startswith(kind + ":"):
            evidence[kind + ":" + field] = evidence.pop(field)
    for category, trait in choices.get("selected", {}).items():
        evidence.pop("selected:" + category, None)
        if any(other != trait for other in choices.get("alternatives", {}).get(category, [])):
            evidence["selected:" + category] = ["selected", trait]
    for kind in ("likes", "dislikes"):
        for category, trait in choices.get(kind, {}).items():
            field = kind + ":" + category
            evidence.pop(field, None)
            evidence[field] = [kind, trait]
    if not evidence:
        screens[screen].pop(round_id)
    save(path, data)


def recall(project: Path, screen: str) -> dict:
    data = inspect(project)
    result = {"scope": data["scope"], "defaults": {}, "likes": {}, "dislikes": {}}
    for scope in ("global", "project"):
        counts = {}
        for evidence in data[scope].get(screen, {}).values():
            for field, (kind, trait) in evidence.items():
                category = field.removeprefix(kind + ":")
                if kind == "selected":
                    pair = category, trait
                    counts[pair] = counts.get(pair, 0) + 1
                    if counts[pair] >= 3:
                        result["defaults"][category] = trait
                else:
                    result[kind][category] = trait
                    opposite = "likes" if kind == "dislikes" else "dislikes"
                    if result[opposite].get(category) == trait:
                        del result[opposite][category]
    for category, trait in list(result["defaults"].items()):
        if category in result["likes"] or result["dislikes"].get(category) == trait:
            del result["defaults"][category]
    return result


def associate(folder: Path, project: Path) -> None:
    validate(folder)
    (folder / ".project").write_text(key(project), encoding="utf-8")


def contains_trait(value, affected):
    if isinstance(value, dict):
        return any(contains_trait(item, affected) for pair in value.items() for item in pair)
    if isinstance(value, list):
        return any(contains_trait(item, affected) for item in value)
    return isinstance(value, str) and any(word in value for word in affected)


def forget(project: Path, trait: str) -> None:
    path = home() / "history.json"
    data = read(path)
    affected = {trait}
    global_change = False
    for scope in ("global", key(project)):
        screens = data.get(scope, {})
        if scope != "global":
            screens = screens.get("screens", {})
        for rounds in screens.values():
            for identity, evidence in list(rounds.items()):
                for field, (kind, value) in list(evidence.items()):
                    category = field.removeprefix(kind + ":")
                    if trait in (category, value, "*"):
                        affected.add(value)
                        if scope == "global":
                            global_change = True
                        del evidence[field]
                if not evidence:
                    del rounds[identity]
    if trait == "*":
        data.pop(key(project), None)
    save(path, data)
    # Only coordinator prompt files may be evicted, never records or previews.
    for folder in owned():
        tag = folder / ".project"
        local = tag.exists() and tag.read_text(encoding="utf-8") == key(project)
        if not local and not global_change:
            continue
        for directory in [folder, *folder.glob("R[0-9]*")]:
            if directory.resolve().parent != folder and directory != folder:
                continue
            for file in directory.glob("*.json"):
                if not re.fullmatch(r"(brief|snapshot[-\w]*|R\d+-[A-D]\d+)\.json", file.name):
                    continue
                prompt = file.read_text(encoding="utf-8-sig")
                try:
                    prompt = json.loads(prompt)
                except json.JSONDecodeError:
                    pass  # Plain-text legacy prompts.
                if (local and trait == "*") or contains_trait(prompt, affected):
                    file.unlink()


def validate(folder):
    if (folder.parent != home() or folder.resolve() != folder
            or not re.fullmatch(r"round-[a-z0-9_]+", folder.name)
            or not (folder / ".owner").is_file()
            or (folder / ".owner").read_text() != folder.name):
        raise ValueError("Unknown round")


def owned():
    for folder in home().glob("round-*"):
        try:
            validate(folder)
        except (OSError, ValueError):
            continue
        yield folder


# The OS releases this lock even on a hard crash.
leases = {}


def acquire(folder):
    validate(folder)
    if folder in leases:
        raise ValueError("Gallery still running")
    handle = (folder / ".owner").open("r+b")
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(128)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        raise
    leases[folder] = handle


def release(folder):
    leases.pop(folder).close()


def cleanup(round_dir: Path) -> None:
    acquire(round_dir)
    try:
        (round_dir / ".closing").touch()
    finally:
        release(round_dir)
    shutil.rmtree(round_dir)


def start():
    for folder in owned():
        if not (folder / ".saved").exists() or (folder / ".closing").exists():
            try:
                cleanup(folder)
            except (ValueError, OSError):
                continue
    folder = Path(tempfile.mkdtemp(prefix="round-", dir=home()))
    (folder / ".owner").write_text(folder.name)
    acquire(folder)
    return folder
