import json
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from pathlib import PurePosixPath
from urllib.parse import urlparse

from t24_ai_model import T24JsonModel


APP_ROOT = Path(__file__).resolve().parent
DATA_ROOT = APP_ROOT.parent
STATIC_ROOT = APP_ROOT / "static"
HOST = "127.0.0.1"
PORT = 8088
MAX_ZIP_BYTES = 50 * 1024 * 1024
MAX_ENTRY_BYTES = 5 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 200 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 5000


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_ROOT), **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/analysis":
            self.send_analysis()
            return
        if path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/analyze-zip":
            self.send_zip_analysis()
            return
        if path == "/api/analyze-json":
            self.send_uploaded_analysis()
            return
        self.send_error(404, "Not found")

    def send_analysis(self):
        payload = T24JsonModel(DATA_ROOT).analyze()
        self.send_json(payload)

    def send_uploaded_analysis(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            request = json.loads(body.decode("utf-8"))
            files = request.get("files", [])
            if not isinstance(files, list):
                raise ValueError("files must be a list")
            payload = T24JsonModel(DATA_ROOT).analyze_uploaded_files(files)
        except Exception as exc:
            self.send_json({"error": str(exc)}, status=400)
            return
        self.send_json(payload)

    def send_zip_analysis(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("Choose a ZIP file before starting analysis.")
            if length > MAX_ZIP_BYTES:
                raise ValueError("ZIP file is larger than the 50 MB upload limit.")

            body = self.rfile.read(length)
            files, archive_info = self.read_zip_records(body)
            payload = T24JsonModel(DATA_ROOT).analyze_uploaded_files(files)
            if not payload.get("products"):
                raise ValueError("No recognizable T24 AA product catalog was found in the ZIP.")
            payload["archive"] = archive_info
        except (ValueError, zipfile.BadZipFile, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.send_json({"error": str(exc)}, status=400)
            return
        except Exception:
            self.send_json({"error": "The ZIP could not be analyzed."}, status=500)
            return
        self.send_json(payload)

    def read_zip_records(self, body):
        files = []
        skipped = []
        total_uncompressed = 0

        with zipfile.ZipFile(BytesIO(body)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ARCHIVE_ENTRIES:
                raise ValueError(f"ZIP contains more than {MAX_ARCHIVE_ENTRIES} entries.")

            for entry in entries:
                if entry.is_dir():
                    continue
                path = PurePosixPath(entry.filename.replace("\\", "/"))
                if path.is_absolute() or ".." in path.parts:
                    raise ValueError(f"Unsafe path found in ZIP: {entry.filename}")
                if entry.flag_bits & 0x1:
                    raise ValueError("Password-protected ZIP files are not supported.")
                if entry.file_size > MAX_ENTRY_BYTES:
                    skipped.append({"path": entry.filename, "reason": "File is larger than 5 MB"})
                    continue

                total_uncompressed += entry.file_size
                if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
                    raise ValueError("ZIP expands beyond the 200 MB safety limit.")
                if entry.compress_size and entry.file_size / entry.compress_size > 250:
                    raise ValueError(f"Suspicious compression ratio in ZIP entry: {entry.filename}")

                try:
                    raw = archive.read(entry)
                    data = json.loads(raw.decode("utf-8-sig"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    skipped.append({"path": entry.filename, "reason": "Not a valid UTF-8 JSON record"})
                    continue
                if not isinstance(data, dict):
                    skipped.append({"path": entry.filename, "reason": "JSON root is not an object"})
                    continue
                files.append({"path": str(path), "name": path.name, "data": data})

        if not files:
            raise ValueError("The ZIP does not contain any valid JSON object records.")
        return files, {
            "entryCount": len(entries),
            "validJsonFiles": len(files),
            "skippedFiles": len(skipped),
            "skipped": skipped[:50],
            "uncompressedBytes": total_uncompressed,
        }

    def send_json(self, payload, status=200):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"T24 AI Explorer running at http://{HOST}:{PORT}")
    print(f"Reading JSON data from {DATA_ROOT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
