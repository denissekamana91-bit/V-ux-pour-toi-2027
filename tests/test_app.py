import itertools
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app


class WishGenerationTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temporary_directory.name) / "wishes.sqlite3"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_generates_five_to_ten_wishes_and_personalizes_general_ending(self):
        result = app.generate_message("Amina", "Diallo", self.database)

        self.assertIn(result["name"], result["message"])
        self.assertGreaterEqual(len(result["wishes"]), 5)
        self.assertLessEqual(len(result["wishes"]), 10)
        self.assertEqual(len(result["wishes"]), len(set(result["wishes"])))
        self.assertIn(result["ending"], app.GENERAL_ENDINGS)
        self.assertIn("Amina", result["message"])

    def test_special_names_are_accent_and_punctuation_insensitive(self):
        cases = {
            "Lydia": "sœur",
            "Louange": "sœur",
            "Ephraïm": "meilleur pote",
            "G.E.K.": "meilleur pote",
            "Ornelle": "bonne amie",
            "Kimia": "loin",
            "Igor": "compagnon de jeux",
        }
        for index, (first_name, expected) in enumerate(cases.items()):
            with self.subTest(first_name=first_name):
                result = app.generate_message(
                    first_name, "Test", self.database.parent / f"special-{index}.sqlite3"
                )
                self.assertIn(expected, result["ending"])

    def test_generates_at_least_sixty_thousand_distinct_five_wish_sequences(self):
        sequences = itertools.combinations(range(len(app.WISHES)), 5)
        self.assertGreaterEqual(sum(1 for _ in sequences), 60_000)

    def test_every_opening_formats_with_both_names(self):
        for opening in app.OPENINGS:
            with self.subTest(opening=opening):
                rendered = opening.format(first="Amina", last="Diallo")
                self.assertIn("Amina", rendered)
                self.assertIn("Diallo", rendered)

    def test_does_not_repeat_a_wish_sequence(self):
        first = app.generate_message("Amina", "Diallo", self.database)
        second = app.generate_message("Amina", "Diallo", self.database)
        self.assertNotEqual(first["wishes"], second["wishes"])

    def test_rejects_missing_names(self):
        with self.assertRaises(ValueError):
            app.generate_message("", "Diallo", self.database)

    def test_returns_service_error_after_all_possible_sequences_are_used(self):
        class FixedRandom:
            @staticmethod
            def randint(_minimum, _maximum):
                return 5

            @staticmethod
            def sample(_population, _count):
                return [0, 1, 2, 3, 4]

            @staticmethod
            def choice(sequence):
                return sequence[0]

        with patch.object(app, "WISHES", app.WISHES[:5]):
            app.generate_message("Amina", "Diallo", self.database, rng=FixedRandom())
            with self.assertRaises(app.MessageLimitReached):
                app.generate_message("Amina", "Diallo", self.database, rng=FixedRandom())


if __name__ == "__main__":
    unittest.main()
