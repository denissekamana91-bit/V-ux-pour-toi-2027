import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import texte as text


class WishGenerationTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "wishes.sqlite3"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_keeps_the_visitor_wishes_in_the_message(self):
        wishes = [f"Mon vœu numéro {number}" for number in range(1, 7)]
        result = text.generate_message("Amina", "Diallo", wishes, self.database)

        self.assertEqual(wishes, result["wishes"])
        self.assertIn("Amina", result["message"])
        self.assertIn("Diallo", result["message"])
        for wish in wishes:
            self.assertIn(wish, result["message"])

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
                    first_name, "Test", ["Mon souhait"] * 5,
                    self.database.parent / f"special-{index}.sqlite3",
                )
                self.assertIn(expected, result["ending"])

    def test_template_library_has_more_than_sixty_thousand_combinations(self):
        self.assertGreaterEqual(text.combination_count(), 60_000)

    def test_each_next_person_gets_a_different_animation(self):
        wishes = ["Mon souhait"] * 5
        first = text.generate_message("Amina", "Diallo", wishes, self.database)
        second = text.generate_message("Jean", "Dupont", wishes, self.database)
        self.assertNotEqual(first["animation"], second["animation"])
        self.assertIn(first["animation"], text.ANIMATIONS)
        self.assertIn(second["animation"], text.ANIMATIONS)

    def test_requires_five_to_ten_wishes(self):
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", ["seulement un"], self.database)
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", ["vœu"] * 11, self.database)

    def test_rejects_blank_wishes(self):
        with self.assertRaises(ValueError):
            text.generate_message("Amina", "Diallo", [""] * 5, self.database)

    def test_database_never_stores_personal_names_or_user_wishes(self):
        wishes = ["Souhait secret"] * 5
        text.generate_message("Amina", "Diallo", wishes, self.database)
        with sqlite3.connect(self.database) as connection:
            tables = {
                row[0]: [column[1] for column in connection.execute(f"PRAGMA table_info({row[0]})")]
                for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            stored_data = str(connection.execute("SELECT * FROM issued_variations").fetchall())
        columns = [column for table_columns in tables.values() for column in table_columns]
        self.assertNotIn("Amina", stored_data)
        self.assertNotIn("Souhait secret", stored_data)
        self.assertNotIn("wish", str(columns))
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
        ):
            text.generate_message("Amina", "Diallo", ["Mon souhait"] * 5, self.database, rng=FixedRandom())
            with self.assertRaises(text.MessageLimitReached):
                text.generate_message("Amina", "Diallo", ["Mon souhait"] * 5, self.database, rng=FixedRandom())


if __name__ == "__main__":
    unittest.main()
