import hashlib
import json
import os
import random
import re
import sqlite3
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from texte import MessageLimitReached as TextMessageLimitReached
from texte import generate_message as compose_message


ROOT = Path(__file__).resolve().parent
HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8000"))
DATABASE = Path(os.environ.get("DATABASE_PATH", str(ROOT / "wishes.sqlite3")))
RANDOM = random.SystemRandom()

OPENINGS = (
    "Un petit mot pour toi, {first} {last}.",
    "Pour commencer l'année du bon pied, {first} {last},",
    "Cher {first} {last},",
    "À toi, {first} {last},",
    "Bonjour {first} {last},",
    "Une pensée pour toi, {first} {last}.",
    "En ce début d'année, {first} {last},",
    "Je voulais prendre un moment pour toi, {first} {last}.",
    "Pour toi, {first} {last}, avec toute mon amitié.",
    "Voici quelques mots tout simples pour toi, {first} {last}.",
)

WISHES = (
    "Je te souhaite une année remplie de santé et de sérénité.",
    "Que tes projets avancent à leur rythme et t'apportent de belles satisfactions.",
    "Je te souhaite des journées lumineuses, même quand elles commencent doucement.",
    "Que tu trouves du temps pour les personnes et les choses qui comptent pour toi.",
    "Je te souhaite de belles occasions d'apprendre, de rire et de découvrir.",
    "Que les efforts que tu fais finissent par porter leurs fruits.",
    "Je te souhaite des rencontres sincères et des conversations qui font du bien.",
    "Que cette année te réserve de bonnes surprises et de nouveaux élans.",
    "Je te souhaite du courage pour les défis et de la fierté pour le chemin parcouru.",
    "Que tu puisses profiter des petits bonheurs autant que des grandes réussites.",
    "Je te souhaite un peu plus de repos et beaucoup de raisons de sourire.",
    "Que tes idées trouvent leur place et tes envies leur occasion.",
    "Je te souhaite de rester entouré de personnes qui t'apprécient vraiment.",
    "Que cette année t'apporte de la confiance pour avancer comme tu le souhaites.",
    "Je te souhaite des moments simples qui deviendront de bons souvenirs.",
    "Que chaque nouveau départ t'approche de ce qui te rend heureux.",
    "Je te souhaite de garder l'espoir même lorsque tout ne va pas comme prévu.",
    "Que tu rencontres de belles opportunités et le courage de les saisir.",
    "Je te souhaite une année généreuse en rires, en amitié et en bons repas.",
    "Que les prochains mois t'apportent la paix d'esprit et l'énergie dont tu as besoin.",
    "Je te souhaite de pouvoir célébrer chaque progrès, petit ou grand.",
    "Que tu gardes près de toi les gens qui te font te sentir à ta place.",
    "Je te souhaite des projets qui te ressemblent et du plaisir à les réaliser.",
    "Que cette année t'offre de beaux souvenirs à raconter plus tard.",
    "Je te souhaite de la patience pour les attentes et de la joie dans les surprises.",
    "Que tu trouves toujours une raison de croire en la suite.",
    "Je te souhaite de belles nouvelles et des journées un peu plus légères.",
    "Que tes talents soient reconnus et tes efforts appréciés.",
    "Je te souhaite beaucoup de douceur envers toi-même tout au long de l'année.",
    "Que les bons moments partagés soient encore plus nombreux cette année.",
    "Je te souhaite de te sentir soutenu dans ce que tu entreprends.",
    "Que la curiosité te mène vers de nouvelles choses qui te plaisent.",
    "Je te souhaite une année à la fois paisible, vivante et pleine de sens.",
    "Que tu puisses regarder derrière toi avec fierté et devant toi avec envie.",
    "Je te souhaite des instants de calme quand tu en as besoin et de fête quand tu en as envie.",
    "Que cette année t'apporte des raisons d'être fier de toi.",
    "Je te souhaite de beaux échanges et des liens qui continuent de grandir.",
    "Que tes journées soient ponctuées de petites choses qui te font du bien.",
    "Je te souhaite la force de recommencer et la joie de voir tes progrès.",
    "Que les prochains chapitres te réservent de belles histoires.",
)

SPECIAL_ENDINGS = {
    "lydie": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "lydia": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "louange": (
        "Merci d'avoir été une si bonne sœur tout au long de cette année. "
        "Ta présence, ton écoute et tous nos moments partagés comptent énormément pour moi. "
        "Je te souhaite le meilleur, ma sœur."
    ),
    "ephraim": (
        "Merci d'être ce meilleur pote sur qui je peux compter. "
        "Tu es bien plus qu'un ami, presque un frère, et je suis vraiment heureux "
        "de t'avoir dans ma vie. Que l'année nous réserve encore de bons souvenirs."
    ),
    "glastone": (
        "Merci d'être ce meilleur pote sur qui je peux compter. "
        "Tu es bien plus qu'un ami, presque un frère, et je suis vraiment heureux "
        "de t'avoir dans ma vie. Que l'année nous réserve encore de bons souvenirs."
    ),
    "gek": (
        "Merci d'être ce meilleur pote sur qui je peux compter. "
        "Tu es bien plus qu'un ami, presque un frère, et je suis vraiment heureux "
        "de t'avoir dans ma vie. Que l'année nous réserve encore de bons souvenirs."
    ),
    "ornelia": (
        "Merci d'avoir été une si bonne amie et une vraie compagne de rire. "
        "Nos discussions et nos moments de joie me sont précieux. "
        "J'espère qu'on partagera encore plein de beaux souvenirs cette année."
    ),
    "ornelle": (
        "Merci d'avoir été une si bonne amie et une vraie compagne de rire. "
        "Nos discussions et nos moments de joie me sont précieux. "
        "J'espère qu'on partagera encore plein de beaux souvenirs cette année."
    ),
    "peace": (
        "Même quand tu étais loin ou moins présente, je pensais à toi et notre lien "
        "est resté important pour moi. Merci pour les bons moments et pour la place "
        "que tu gardes dans ma vie. Je te souhaite une année douce, Peace."
    ),
    "kimia": (
        "Même quand tu étais loin ou moins présente, je pensais à toi et notre lien "
        "est resté important pour moi. Merci pour les bons moments et pour la place "
        "que tu gardes dans ma vie. Je te souhaite une année douce, Kimia."
    ),
    "manuel": (
        "Merci pour tous ces bons moments et toutes nos parties ensemble. "
        "Tu es un super compagnon de jeux, et j'espère qu'on partagera encore "
        "beaucoup de victoires, de fous rires et de belles parties."
    ),
    "igor": (
        "Merci pour tous ces bons moments et toutes nos parties ensemble. "
        "Tu es un super compagnon de jeux, et j'espère qu'on partagera encore "
        "beaucoup de victoires, de fous rires et de belles parties."
    ),
}

GENERAL_ENDINGS = (
    "Je voulais surtout te dire merci pour ta place dans ma vie. "
    "Je te souhaite de croire en toi et d'avancer à ton rythme. "
    "Je serai toujours heureux de partager de bons moments avec toi.",
    "Merci pour les moments que nous avons déjà partagés. "
    "J'espère que les prochains mois nous donneront d'autres occasions de rire, "
    "de discuter et de profiter de la vie.",
    "Peu importe les hauts et les bas, n'oublie pas que tu as en toi de quoi avancer. "
    "Je te souhaite une belle année et je suis content de te connaître.",
    "Prends soin de toi, célèbre tes progrès et n'hésite pas à demander du soutien "
    "quand tu en as besoin. Je te souhaite plein de belles choses.",
    "J'espère que tu garderas le sourire, même les jours un peu plus compliqués. "
    "Merci d'être toi, et que cette année t'apporte de belles raisons d'espérer.",
)


class MessageLimitReached(Exception):
    pass


def normalize_name(value):
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]", "", without_accents)


def clean_name(value, label):
    if not isinstance(value, str):
        raise ValueError(f"Le champ {label} est obligatoire.")
    value = re.sub(r"\s+", " ", value).strip()
    if not value or len(value) > 50 or not value.isprintable():
        raise ValueError(f"Vérifie le champ {label} (1 à 50 caractères).")
    return value


def generate_message(first_name, last_name, database=DATABASE, rng=RANDOM):
    first_name = clean_name(first_name, "prénom")
    last_name = clean_name(last_name, "nom")
    database = Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(database, timeout=10) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS issued_sequences (
                signature TEXT PRIMARY KEY
            )"""
        )
        connection.execute("BEGIN IMMEDIATE")
        for _ in range(100):
            count = rng.randint(5, 10)
            selected = rng.sample(range(len(WISHES)), count)
            signature = hashlib.sha256(
                json.dumps(selected, separators=(",", ":")).encode("ascii")
            ).hexdigest()
            cursor = connection.execute(
                "INSERT OR IGNORE INTO issued_sequences VALUES (?)",
                (signature,),
            )
            if cursor.rowcount:
                break
        else:
            raise MessageLimitReached

    ending = SPECIAL_ENDINGS.get(normalize_name(first_name))
    if ending is None:
        ending = rng.choice(GENERAL_ENDINGS)

    opening = rng.choice(OPENINGS).format(first=first_name, last=last_name)
    wishes = [WISHES[index] for index in selected]
    return {
        "name": first_name,
        "wishes": wishes,
        "ending": ending,
        "message": "\n\n".join((opening, *wishes, ending, "Hervé SEKAMANA")),
    }


class SiteHandler(BaseHTTPRequestHandler):
    def send_body(self, status, body, content_type):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def send_json(self, status, payload):
        self.send_body(status, json.dumps(payload, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/healthz":
            self.send_body(200, "ok", "text/plain; charset=utf-8")
            return
        assets = {
            "/": ROOT / "welcome.html",
            "/welcome.html": ROOT / "welcome.html",
            "/static/site.css": ROOT / "static" / "site.css",
            "/static/site.js": ROOT / "static" / "site.js",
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
        if urlsplit(self.path).path != "/api/wishes":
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
                payload.get("wishes"),
                DATABASE,
            )
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        except TextMessageLimitReached:
            self.send_json(503, {"error": "Toutes les combinaisons de vœux ont été utilisées."})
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
