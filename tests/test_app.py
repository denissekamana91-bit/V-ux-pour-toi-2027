import sqlite3
import json
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

import animation
import app
import gemini
import texte as text


class WishGenerationTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "wishes.sqlite3"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_keeps_the_visitor_resolutions_and_builds_a_long_letter(self):
        resolutions = [f"Ma résolution numéro {number}" for number in range(1, 7)]
        result = text.generate_message("Amina", "Diallo", resolutions, self.database)

        self.assertEqual(resolutions, [card["resolution"] for card in result["resolutions"]])
        self.assertIn("Amina", result["message"])
        self.assertIn("Diallo", result["message"])
        self.assertGreater(len(result["message"]), 1_000)
        self.assertEqual(len(resolutions), len(result["resolutions"]))
        for card in result["resolutions"]:
            self.assertTrue(card["reflection"])
            self.assertTrue(card["suggestion"])
            self.assertIn(card["resolution"], result["message"])

    def test_special_names_are_accent_and_punctuation_insensitive(self):
        cases = {
            "Lydie": "bonne sœur",
            "Lydia": "bonne sœur",
            "Louange": "bonne sœur",
            "Ephraïm": "meilleur pote",
            "Glastone": "meilleur pote",
            "G.E.K.": "meilleur pote",
            "Ornelia": "bonne amie",
            "Ornelle": "bonne amie",
            "Peace": "étais loin",
            "Kimia": "étais loin",
            "Manuel": "compagnon de jeux",
            "Igor": "compagnon de jeux",
        }
        for index, (first_name, expected) in enumerate(cases.items()):
            with self.subTest(first_name=first_name):
                result = text.generate_message(
                    first_name, "Test", ["Ma résolution"] * 5,
                    self.database.parent / f"special-{index}.sqlite3",
                )
                self.assertIn(expected, result["ending"])

    def test_template_library_has_more_than_sixty_thousand_combinations(self):
        self.assertGreaterEqual(text.combination_count(), 60_000)

    def test_each_next_person_gets_a_different_animation(self):
        resolutions = ["Ma résolution"] * 5
        first = text.generate_message("Amina", "Diallo", resolutions, self.database)
        second = text.generate_message("Jean", "Dupont", resolutions, self.database)
        self.assertNotEqual(first["animation"]["id"], second["animation"]["id"])
        self.assertIn(first["animation"], animation.ANIMATIONS)
        self.assertIn(second["animation"], animation.ANIMATIONS)

    def test_requires_five_to_ten_resolutions(self):
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", ["seulement une"], self.database)
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", ["résolution"] * 11, self.database)

    def test_rejects_blank_resolutions(self):
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", [""] * 5, self.database)

    def test_database_never_stores_personal_names_or_user_resolutions(self):
        resolutions = ["Résolution secrète"] * 5
        text.generate_message("Amina", "Diallo", resolutions, self.database)
        with sqlite3.connect(self.database) as connection:
            tables = {
                row[0]: [column[1] for column in connection.execute(f"PRAGMA table_info({row[0]})")]
                for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            stored_data = str(connection.execute("SELECT * FROM issued_variations").fetchall())
        columns = [column for table_columns in tables.values() for column in table_columns]
        self.assertNotIn("Amina", stored_data)
        self.assertNotIn("Résolution secrète", stored_data)
        self.assertNotIn("resolution", str(columns))
        self.assertNotIn("name", str(columns))

    def test_reports_when_all_template_combinations_are_used(self):
        class FixedRandom:
            @staticmethod
            def choice(sequence):
                return sequence[0]

            @staticmethod
            def randrange(_length):
                return 0

        with (
            patch.object(text, "OPENINGS", ("Bonjour {first} {last}.",)),
            patch.object(text, "TRANSITIONS", ("Je te souhaite :",)),
            patch.object(text, "ENCOURAGEMENTS", ("avance à ton rythme.",)),
            patch.object(text, "GENERAL_CLOSINGS", ("Belle année.",)),
            patch.object(text, "LONG_INTROS", ("Je crois en toi.",)),
            patch.object(text, "RESOLUTION_REFLECTIONS", ("Tu peux essayer.",)),
            patch.dict(text.RESOLUTION_SUGGESTIONS, {"general": ("Commence doucement.",)}),
        ):
            text.generate_message("Amina", "Diallo", ["Ma résolution"] * 5, self.database, rng=FixedRandom())
            with self.assertRaises(text.MessageLimitReached):
                text.generate_message("Amina", "Diallo", ["Ma résolution"] * 5, self.database, rng=FixedRandom())

    def test_suggestions_match_the_resolution_topic(self):
        self.assertEqual("health", text.resolution_category("Faire plus de sport"))
        self.assertEqual("learning", text.resolution_category("Lire plus de livres"))
        self.assertEqual("general", text.resolution_category("Trouver mon propre équilibre"))


class GeminiClosingTests(unittest.TestCase):
    def test_requires_an_api_key_before_making_a_request(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(gemini, "urlopen") as request:
            with self.assertRaises(gemini.GeminiError):
                gemini.generate_closing("Lydie", ["Prendre du temps pour moi"])
        request.assert_not_called()

    def test_accented_and_punctuated_special_names_match_their_closing_rules(self):
        self.assertIn("meilleur pote", gemini._relationship_note("Ephraïm"))
        self.assertIn("meilleur pote", gemini._relationship_note("G.E.K."))
        self.assertIn("compagne de rire", gemini._relationship_note("Ornelle"))

    def test_sends_resolution_context_and_special_name_guidance_to_gemini(self):
        response_data = {
            "candidates": [{
                "content": {
                    "parts": [{"text": "Merci d'être une sœur si précieuse. Je te souhaite une année pleine de joie."}]
                }
            }]
        }

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            @staticmethod
            def read():
                return json.dumps(response_data).encode("utf-8")

        with patch.object(gemini, "urlopen", return_value=FakeResponse()) as urlopen:
            closing = gemini.generate_closing(
                "Lydie", ["Prendre du temps pour moi"], api_key="test-key", model="gemini-test-flash"
            )

        request = urlopen.call_args.args[0]
        prompt = json.loads(request.data)["contents"][0]["parts"][0]["text"]
        self.assertIn("une très bonne sœur", prompt)
        self.assertIn("Prendre du temps pour moi", prompt)
        self.assertNotIn('"nom"', prompt)
        self.assertIn("sœur si précieuse", closing)
        self.assertEqual("test-key", request.get_header("X-goog-api-key"))
        self.assertNotIn("test-key", request.full_url)

    def test_rejects_an_empty_gemini_response(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            @staticmethod
            def read():
                return b'{"candidates":[]}'

        with patch.object(gemini, "urlopen", return_value=FakeResponse()):
            with self.assertRaises(gemini.GeminiError):
                gemini.generate_closing(
                    "Amina", ["Lire davantage"], api_key="test-key", model="gemini-test-flash"
                )

    def test_retries_a_short_gemini_closing_before_returning_it(self):
        long_closing = (
            "Merci pour ton énergie et tes beaux projets. Que cette année te permette "
            "d'avancer à ton rythme, de prendre soin de toi et de partager de nombreux "
            "moments heureux avec les personnes qui comptent."
        )

        class FakeResponse:
            def __init__(self, text):
                self.text = text

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return json.dumps({
                    "candidates": [{
                        "content": {"parts": [{"text": self.text}]},
                        "finishReason": "STOP",
                    }]
                }).encode("utf-8")

        with patch.object(
            gemini,
            "urlopen",
            side_effect=[FakeResponse("Bonne année !"), FakeResponse(long_closing)],
        ) as urlopen:
            closing = gemini.generate_closing(
                "Amina", ["Lire davantage"], api_key="test-key", model="gemini-test-flash"
            )

        self.assertEqual(long_closing, closing)
        self.assertEqual(2, urlopen.call_count)
        retry_prompt = json.loads(urlopen.call_args.args[0].data)["contents"][0]["parts"][0]["text"]
        self.assertIn("réponse était trop courte ou coupée", retry_prompt)

    def test_discovers_available_flash_model_when_configured_model_is_missing(self):
        closing_text = (
            "Merci pour ton énergie et tes beaux projets. Que cette année te permette "
            "d'avancer à ton rythme et de partager de nombreux moments heureux."
        )

        class FakeResponse:
            def __init__(self, body):
                self.body = body

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return json.dumps(self.body).encode("utf-8")

        missing_model = HTTPError(
            "https://generativelanguage.googleapis.com/",
            404,
            "not found",
            {},
            None,
        )
        responses = [
            missing_model,
            FakeResponse({
                "models": [
                    {"name": "models/gemini-image-flash", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-3-flash-preview", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2-flash", "supportedGenerationMethods": ["generateContent"]},
                ]
            }),
            FakeResponse({
                "candidates": [{
                    "content": {"parts": [{"text": closing_text}]}
                }]
            }),
        ]
        with (
            patch.object(gemini, "MODEL_CACHE", None),
            patch.object(gemini, "urlopen", side_effect=responses) as urlopen,
        ):
            closing = gemini.generate_closing(
                "Amina", ["Lire davantage"], api_key="test-key", model="retired-model"
            )

        self.assertIn("beaux projets", closing)
        requests = [call.args[0] for call in urlopen.call_args_list]
        self.assertIn("/models", requests[1].full_url)
        self.assertIn("/models/gemini-2-flash:generateContent", requests[2].full_url)

    def test_api_errors_suggest_the_matching_configuration_check(self):
        cases = {
            400: "GEMINI_MODEL",
            403: "GEMINI_API_KEY",
            404: "modèle Gemini",
            429: "quota",
        }
        for status, expected_hint in cases.items():
            with self.subTest(status=status):
                http_error = HTTPError(
                    "https://generativelanguage.googleapis.com/",
                    status,
                    "API error",
                    {},
                    None,
                )
                with patch.object(gemini, "urlopen", side_effect=http_error):
                    with self.assertRaises(gemini.GeminiError) as raised:
                        gemini.generate_closing(
                            "Amina", ["Lire davantage"], api_key="test-key", model="gemini-test-flash"
                        )
                self.assertIn(expected_hint, str(raised.exception))
                self.assertNotIn("test-key", str(raised.exception))


class ResolutionsApiTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "wishes.sqlite3"
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.SiteHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temporary_directory.cleanup()

    def test_route_uses_gemini_closing_in_the_returned_letter(self):
        payload = {
            "firstName": "Manuel",
            "lastName": "Test",
            "resolutions": [f"Résolution {number}" for number in range(1, 6)],
        }
        with (
            patch.object(app, "DATABASE", self.database),
            patch.object(app, "generate_closing", return_value="Mon mot final rédigé par Gemini.") as generate,
        ):
            connection = HTTPConnection("127.0.0.1", self.server.server_port)
            connection.request(
                "POST",
                "/api/resolutions",
                json.dumps(payload),
                {"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            result = json.loads(response.read())

        self.assertEqual(200, response.status)
        self.assertEqual("Mon mot final rédigé par Gemini.", result["ending"])
        self.assertIn(result["ending"], result["message"])
        generate.assert_called_once_with("Manuel", payload["resolutions"])

    def test_route_surfaces_gemini_configuration_errors(self):
        payload = {
            "firstName": "Amina",
            "lastName": "Test",
            "resolutions": [f"Résolution {number}" for number in range(1, 6)],
        }
        with (
            patch.object(app, "DATABASE", self.database),
            patch.object(app, "generate_closing", side_effect=gemini.GeminiError("Clé Gemini manquante.")),
        ):
            connection = HTTPConnection("127.0.0.1", self.server.server_port)
            connection.request(
                "POST",
                "/api/resolutions",
                json.dumps(payload),
                {"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            result = json.loads(response.read())

        self.assertEqual(503, response.status)
        self.assertEqual("Clé Gemini manquante.", result["error"])


if __name__ == "__main__":
    unittest.main()
