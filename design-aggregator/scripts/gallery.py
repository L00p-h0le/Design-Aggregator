import argparse
import json
import mimetypes
import re
import secrets
import sys
import tempfile
import threading
import webbrowser
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import ProxyHandler, build_opener

WEB = Path(__file__).with_name("web")
SKILLS = dict(zip("ABCD", ["Anthropic Frontend Design", "UI UX Pro Max", "Design Taste", "Impeccable"]))
SLOTS = [f"{letter}{n}" for n in range(1, 4) for letter in SKILLS]
WORKERS = dict(zip("ABCD", ["frontend-design", "ui-ux-pro-max", "design-taste-frontend", "impeccable"]))
ASSETS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".js", ".css", ".woff", ".woff2", ".ttf", ".avif"}


def create_round(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=root, prefix="round-"))
    (folder / "records").mkdir()
    for slot in SLOTS:
        (folder / slot / "1").mkdir(parents=True)
    return folder


def prepare_brief(round_dir: Path, brief: dict) -> Path:
    prompt = (WEB.parents[1] / "references/worker.md").read_text(encoding="utf-8")
    path = round_dir / "brief.json"
    data = json.dumps({"prompt": prompt, "snapshot": brief}, indent=2, allow_nan=False)
    with path.open("x", encoding="utf-8") as file:
        file.write(data)
    return path


def assignments(brief: Path):
    for letter, skill in WORKERS.items():
        outputs = [str(brief.parent / slot / "1") for slot in SLOTS if slot.startswith(letter)]
        yield dict(brief=str(brief), skill=skill, outputs=outputs)


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag in ("form", "base") or (tag == "meta" and "http-equiv" in dict(attrs)):
            raise ValueError("Preview navigation is disabled")
        for key, value in attrs:
            value = value or ""
            if key in ("action", "formaction", "ping"):
                raise ValueError("Preview submission is disabled")
            if key in ("href", "xlink:href") and tag != "link" and not value.startswith("#"):
                raise ValueError("Only fragment links are allowed")
            if key in ("src", "poster") or (tag == "link" and key == "href"):
                self.urls.append(value)
            if key in ("srcset", "imagesrcset"):
                # Only trailing commas delimit candidates inside a URL token.
                while value := value.lstrip(", \t\n\f\r"):
                    url = re.match(r"[^ \t\n\f\r]+", value)[0]
                    self.urls.append(url.rstrip(","))
                    value = value[len(url):]
                    if not url.endswith(","):
                        value = value.partition(",")[2]


def snapshot(folder):
    files = {}
    for path in [folder, *folder.rglob("*")]:
        if path.resolve(strict=True) != path.absolute() or path.is_symlink():
            raise ValueError("Linked preview path")
        if path.is_dir():
            continue
        name = path.relative_to(folder).as_posix()
        if name in ("index.html", "thumb.png") or (
            name.startswith("assets/") and path.suffix.lower() in ASSETS
        ):
            if path.stat().st_nlink != 1:
                raise ValueError("Linked preview file")
            files[name] = path.read_bytes()
    if not files.get("index.html") or not files.get("thumb.png"):
        raise ValueError("Missing preview or thumbnail")
    parser = References()
    parser.feed(files["index.html"].decode())
    parser.close()
    for url in parser.urls:
        if url.startswith(("data:", "#")):
            continue
        ref = urlsplit(url)
        name = unquote(ref.path).removeprefix("./")
        if ref.scheme or ref.netloc or name not in files:
            raise ValueError("Invalid asset")
    return files


def publish(round_dir: Path, slot: str, attempt: int) -> bool:
    if slot not in SLOTS or type(attempt) is not int or attempt < 1:
        return False
    control = json.loads((round_dir / "control.json").read_text())
    url = f"http://127.0.0.1:{control['port']}/{control['token']}/publish/{slot}/{attempt}"
    with build_opener(ProxyHandler({})).open(url, data=b"") as response:
        return json.load(response)


def make_server(round_dir):
    round_dir = round_dir.resolve()
    entries = {}
    assets = {}
    for slot in SLOTS:
        entries[slot] = dict(round=round_dir.name, slot=slot, attempt=1,
                             skill=SKILLS[slot[0]], challenge=int(slot[1]),
                             status="pending", thumbnail=None, preview=None)

    if (round_dir / "current/1").is_dir():
        entries["current"] = dict(round=round_dir.name, slot="current", attempt=1,
                                  skill="Current page", challenge=None,
                                  status="pending", thumbnail=None, preview=None)

    token = secrets.token_urlsafe()
    lock = threading.Lock()

    def commit(slot, attempt):
        entry = entries[slot]
        if entry["status"] != "pending" or entry["attempt"] != attempt:
            return False
        prefix = f"/{slot}/{attempt}/"
        try:
            files = snapshot(round_dir / slot / str(attempt))
            ready = dict(entry, status="ready", preview=prefix + "index.html",
                         thumbnail=prefix + "thumb.png")
            record = round_dir / "records" / f"{slot}.json"
            temporary = record.with_suffix(".tmp")
            temporary.write_text(json.dumps(ready))
            temporary.replace(record)
        except (OSError, ValueError, RuntimeError):
            return False
        with lock:
            assets.update({prefix + name: data for name, data in files.items()})
            entries[slot] = ready
        return True

    if "current" in entries and not commit("current", 1):
        raise ValueError("Invalid current page reference")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Control paths include the private token.

        def reply(self, data, mime, policy="default-src 'none'"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", policy)
            self.end_headers()
            self.wfile.write(data)

    class Control(Handler):
        def do_POST(self):
            match = re.fullmatch(f"/{token}/publish/" + r"([A-D][1-3])/([1-9][0-9]{0,9})", self.path)
            if not match:
                return self.send_error(404)
            result = commit(match[1], int(match[2]))
            self.reply(json.dumps(result).encode(), "application/json")

    class Gallery(Handler):
        def do_GET(self):
            origin = f"http://127.0.0.1:{self.server.server_port}"
            if self.headers.get("Host") != origin.removeprefix("http://"):
                return self.send_error(403)
            path = unquote(urlsplit(self.path).path)
            if path == "/":
                return self.reply((WEB / "index.html").read_bytes(), "text/html; charset=utf-8",
                                  "default-src 'self'; script-src 'self'; style-src 'self'; base-uri 'none'; frame-ancestors 'none'")
            if path in ("/gallery.css", "/gallery.js"):
                mime = "text/css" if path.endswith(".css") else "text/javascript"
                return self.reply((WEB / path[1:]).read_bytes(), mime)
            with lock:
                if path == "/manifest.json":
                    data = json.dumps(list(entries.values())).encode()
                else:
                    data = assets.get(path)
            if data is None:
                return self.send_error(404)
            mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
            scripts = "'none'"
            if path.endswith("/index.html"):
                nonce = secrets.token_urlsafe()
                scripts = f"'nonce-{nonce}'"
                bridge = (WEB / "bridge.js").read_bytes()
                # Run before any preview markup, including malformed or unclosed tags.
                data = re.sub(br"^\s*<!doctype html\s*>", b"", data, flags=re.I)
                data = (f'<!doctype html><script nonce="{nonce}">'.encode() +
                        bridge + b"</script>" + data)
                mime = "text/html; charset=utf-8"
            policy = ("default-src 'none'; sandbox allow-scripts; frame-ancestors 'self'; "
                      f"script-src {scripts}; style-src {origin} 'unsafe-inline'; "
                      f"img-src {origin} data:; font-src {origin} data:; base-uri 'none'; form-action 'none'")
            self.reply(data, mime, policy)

    class GalleryServer(ThreadingHTTPServer):
        def server_close(self):
            if control_thread.is_alive():
                control.shutdown()
                credentials.unlink(missing_ok=True)
            control.server_close()
            super().server_close()

    control = HTTPServer(("127.0.0.1", 0), Control)
    control_thread = threading.Thread(target=control.serve_forever, daemon=True)
    server = GalleryServer(("127.0.0.1", 0), Gallery)
    credentials = round_dir / "control.json"
    credentials.write_text(json.dumps(dict(port=control.server_port, token=token)))
    control_thread.start()

    return server


def serve(round_dir: Path) -> None:
    with make_server(round_dir) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(round_dir, flush=True)
        print(url, flush=True)
        webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("start")
    prepare_cmd = commands.add_parser("prepare")
    prepare_cmd.add_argument("round_dir", type=Path)
    prepare_cmd.add_argument("snapshot", type=Path)
    publish_cmd = commands.add_parser("publish")
    publish_cmd.add_argument("round_dir", type=Path)
    publish_cmd.add_argument("slot", choices=SLOTS)
    publish_cmd.add_argument("attempt", type=int)
    args = parser.parse_args()
    if args.command == "start":
        serve(create_round(Path(tempfile.gettempdir()) / "design-aggregator"))
    elif args.command == "prepare":
        brief = prepare_brief(args.round_dir, json.loads(args.snapshot.read_text(encoding="utf-8-sig")))
        for assignment in assignments(brief):
            print(json.dumps(assignment))
    else:
        sys.exit(0 if publish(args.round_dir, args.slot, args.attempt) else 1)
