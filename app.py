import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from gemini import GeminiError, generate_closing, generate_details
from texte import MessageLimitReached as TextMessageLimitReached
from texte import generate_message as compose_message


ROOT = Path(__file__).resolve().parent
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
DATABASE = Path(os.environ.get("DATABASE_PATH", str(ROOT / "wishes.sqlite3")))

class SiteHandler(BaseHTTPRequestHandler):
    def send_body(self, status, body, content_type):
        encoded = body.encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(encoded)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(encoded)
        except (BrokenPipeError, ConnectionResetError):
            print("Le visiteur a quitté la page avant la réponse.", flush=True)

    def send_json(self, status, payload):
        self.send_body(status, json.dumps(payload, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/healthz":
            self.send_body(200, "ok", "text/plain; charset=utf-8")
            return
        if path == "/favicon.ico":
            self.send_body(204, "", "image/x-icon")
            return
        assets = {
            "/": ROOT / "welcome.html",
            "/welcome.html": ROOT / "welcome.html",
            "/static/site.css": ROOT / "static" / "site.css",
            "/static/site.js": ROOT / "static" / "site.js",
            "/static/film.css": ROOT / "static" / "film.css",
            "/static/film.js": ROOT / "static" / "film.js",
        }
        asset = assets.get(path)
        if asset is None or not asset.is_file():
            self.send_body(404, "Page introuvable.", "text/plain; charset=utf-8")
            return
        content_type = "text/html; charset=utf-8" if asset.suffix == ".html" else (
            "text/css; charset=utf-8" if asset.suffix == ".css" else
            "text/javascript; charset=utf-8"
        )
        self.send_body(200, asset.read_text(encoding="utf-8"), content_type)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/resolutions":
            self.send_json(404, {"error": "Adresse introuvable."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "Requête invalide."})
            return
        if length <= 0 or length > 4096:
            self.send_json(413, {"error": "Requête trop volumineuse."})
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "Le formulaire envoyé est invalide."})
            return
        if not isinstance(payload, dict):
            self.send_json(400, {"error": "Le formulaire envoyé est invalide."})
            return
        try:
            result = compose_message(
                payload.get("firstName"),
                payload.get("lastName"),
                payload.get("resolutions"),
                DATABASE,
            )
            details = generate_details(
                result["name"], [card["resolution"] for card in result["resolutions"]]
            )
            if details:
                for key in ("intro", "encouragement"):
                    result["message"] = result["message"].replace(result[key], details[key], 1)
                    result[key] = details[key]
                for card, reflection in zip(result["resolutions"], details["reflections"]):
                    result["message"] = result["message"].replace(card["reflection"], reflection, 1)
                    card["reflection"] = reflection
            try:
                generated_closing = generate_closing(
                    result["name"],
                    [card["resolution"] for card in result["resolutions"]],
                )
            except GeminiError as error:
                # Le mot composé par texte.py reste en place.
                print(f"Gemini indisponible, texte local utilisé : {error}")
            else:
                result["message"] = result["message"].replace(result["ending"], generated_closing, 1)
                result["ending"] = generated_closing
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        except TextMessageLimitReached:
            self.send_json(503, {"error": "Toutes les combinaisons de lettres ont été utilisées."})
            return
        self.send_json(200, result)

    def log_message(self, format_string, *args):
        print("%s - %s" % (self.address_string(), format_string % args))


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), SiteHandler)
    print(f"Le site est prêt sur http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        server.server_close()
