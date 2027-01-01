import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import animation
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


if __name__ == "__main__":
    unittest.main()
