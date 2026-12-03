"""Local read-only explorer for saved PopManga, CKG and CRL artifacts."""
import argparse
import errno
from collections import Counter
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from comics_qa.tasks.graph.crl.artifacts import load_world
from comics_qa.tasks.graph.crl.interpreter import Interpreter
from comics_qa.tasks.graph.crl.proof_checker import ProofChecker
from comics_qa.tasks.graph.crl.rich_contract import load_optional

DEFAULT_ROOT = Path("/data/151-3/comics/ComicsQA_Benchmark")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def image_content_type(data):
    # Some PopManga files have a .jpg suffix but contain WebP data.
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(bytes.fromhex("ffd8ff")):
        return "image/jpeg"
    if data.startswith(bytes.fromhex("89504e470d0a1a0a")):
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    raise ValueError("Unsupported page image format")


class Explorer:
    def __init__(self, root, images=None, release=None):
        self.root = root.resolve()
        self.images = (images or self.root / "PopManga_Test/images").resolve()
        self.release = (release or self.root / "release/comicsqa_v0").resolve()
        self.graphs = self.root / "evidence/ckg/v1"
        self.visibility = self.root / "evidence/name_visibility/v1"
        self.rich = self.root / "evidence/ckg3/v1"
        with (self.root / "core/v1/chapters.jsonl").open(encoding="utf-8") as stream:
            self.chapters = {row["chapter_id"]: row for row in map(json.loads, stream)}
        self.manifests = {"chapters": list(self.chapters.values())}
        with (self.root / "core/v1/pages.jsonl").open(encoding="utf-8") as stream:
            self.pages = {row["page_id"]: row for row in map(json.loads, stream)}

    @lru_cache(maxsize=1)
    def release_catalog(self):
        manifest = read(self.release / "manifest.json")
        with (self.release / "items.jsonl").open(encoding="utf-8") as stream:
            items = list(map(json.loads, stream))
        chapters = {}
        for item in items:
            chapter_id = item["chapter_id"]
            if chapter_id not in chapters:
                chapter = self.chapters[chapter_id]
                chapters[chapter_id] = {
                    "title": f'{chapter["series"]} · Ch. {chapter["chapter_number"]}',
                    "series": chapter["series"],
                    "pages": chapter["page_ids"],
                }
            pages = chapters[chapter_id]["pages"]
            if any(type(n) is not int or not 1 <= n <= len(pages)
                   for n in item["complexity"]["necessary_pages"]):
                raise ValueError(f'Invalid release page reference for {item["id"]}')
        return json.dumps({"version": manifest["version"], "status": manifest["release_status"],
                           "items": items, "chapters": chapters}, ensure_ascii=False).encode("utf-8")

    def chapter_id(self, chapter):
        if chapter not in self.chapters:
            raise KeyError("Unknown chapter")
        return chapter

    @lru_cache(maxsize=3)
    def world(self, chapter):
        self.chapter_id(chapter)
        graph, visibility, pins = load_world(self.graphs, self.visibility, chapter)
        rich = load_optional(self.graphs, self.visibility, self.rich, chapter, pins)
        return graph, visibility, rich

    def chapter(self, chapter):
        g, v, rich = self.world(chapter)
        return {
            "meta": self.chapters[chapter],
            "nodes": [{k: val for k, val in n.items() if k not in ("sources", "appearance_ids", "image_path")}
                      for n in g["nodes"]],
            "facts": [[f["fact_id"], f["rel"], f["args"], f["origin"], f["page_ids"], f["answer_eligible"]]
                      for f in g["facts"]],
            "relations": Counter(f["rel"] for f in g["facts"]),
            "coverage": [{k: c[k] for k in ("coverage_id", "page_id", "family", "status", "basis")}
                         for c in g["coverage"]],
            "visibility": v["visibility"],
            "transcripts": [{k: t.get(k) for k in ("id", "text_id", "page_id", "consensus", "magi_text", "paddle_text", "status", "quote_eligible")}
                            for t in rich["transcripts"]] if rich else [],
        }

    def detail(self, chapter, identifier):
        g, v, r = self.world(chapter)
        groups = [(g["nodes"], "id"), (g["facts"], "fact_id"), (g["coverage"], "coverage_id"),
                  (v["evidence"], "evidence_id")]
        if r:
            groups.extend((r[k], "id") for k in ("facts", "coverage", "transcripts"))
        for rows, key in groups:
            for row in rows:
                if row.get(key) == identifier:
                    return row
        raise KeyError("Evidence ID not found in this chapter")

    def image(self, page):
        if page not in self.pages:
            raise KeyError("Unknown page")
        path = (self.images / self.pages[page]["relative_path"]).resolve()
        if self.images not in path.parents:
            raise ValueError("Page image resolves outside the configured image root")
        return path

    def execute(self, chapter, program, strict=False):
        if not isinstance(program, str) or not (0 < len(program.strip()) <= 3000):
            raise ValueError("Enter a CRL expression of 1–3000 characters")
        if type(strict) is not bool:
            raise ValueError("strict must be a boolean")
        g, v, r = self.world(chapter)
        runner = Interpreter(g, v, max_steps=500, allow_closed_assumed=not strict, rich=r)
        execution = runner.execute(program)
        if execution["result"]["status"] == "ERROR":
            return {"execution": execution, "check": None}
        checker = ProofChecker(g, v, max_steps=500, allow_closed_assumed=not strict, rich=r)
        return {"execution": execution, "check": checker.check(execution, program)}


def handler_for(explorer):
    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self, data, content_type, status=200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(data)

        def send_json(self, data, status=200):
            self.send_bytes(json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8", status)

        def do_GET(self):
            url = urlsplit(self.path)
            args = parse_qs(url.query)
            def get(key):
                return args.get(key, [""])[0]
            try:
                if url.path == "/api/release":
                    self.send_bytes(explorer.release_catalog(), "application/json; charset=utf-8")
                elif url.path in ("/release", "/release/", "/release.js", "/release.css", "/", "/app.js", "/graph.js", "/style.css"):
                    name = "index.html" if url.path == "/" else url.path[1:]
                    if url.path in ("/release", "/release/"):
                        name = "release.html"
                    self.send_bytes((HERE / name).read_bytes(), mimetypes.guess_type(name)[0] + "; charset=utf-8")
                elif url.path == "/api/chapters":
                    self.send_json(explorer.manifests)
                elif url.path == "/api/chapter":
                    self.send_json(explorer.chapter(get("chapter")))
                elif url.path == "/api/detail":
                    self.send_json(explorer.detail(get("chapter"), get("id")))
                elif url.path == "/api/image":
                    path = explorer.image(get("page"))
                    data = path.read_bytes()
                    self.send_bytes(data, image_content_type(data))
                else:
                    self.send_json({"error": "Route not found"}, 404)
            except (KeyError, FileNotFoundError) as exc:
                self.send_json({"error": str(exc)}, 404)
            except (ValueError, OSError) as exc:
                self.send_json({"error": str(exc)}, 400)

        def do_POST(self):
            if self.path != "/api/crl":
                self.send_json({"error": "Route not found"}, 404)
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 16000 or self.headers.get_content_type() != "application/json":
                    raise ValueError("Expected a small JSON request")
                request = json.loads(self.rfile.read(length))
                if not isinstance(request, dict):
                    raise ValueError("Expected a JSON object")
                self.send_json(explorer.execute(request["chapter"], request["program"], request.get("strict", False)))
            except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
                self.send_json({"error": str(exc)}, 400)
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--images", type=Path)
    parser.add_argument("--release", type=Path, help="Override release/comicsqa_v0 under the data root")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    explorer = Explorer(args.root, args.images, args.release)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(explorer))
    except OSError as exc:
        if exc.errno != errno.EADDRINUSE:
            raise
        alternate = 8766 if args.port != 8766 else 8767
        raise SystemExit(
            f"Port {args.port} is already in use. Try "
            f"python3 visualization/server.py --port {alternate} "
            f"and open http://127.0.0.1:{alternate}/release."
        ) from None
    with server as httpd:
        print(f"ComicsQA Explorer · http://127.0.0.1:{httpd.server_port}", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
