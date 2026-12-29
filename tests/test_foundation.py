import unittest
from unittest.mock import patch

from app.config import get_settings
from app.sources import SOURCES


class FoundationTests(unittest.TestCase):
    def test_primary_sources(self):
        self.assertEqual(len(SOURCES), 7)
        self.assertEqual(len({source.name for source in SOURCES}), 7)
        self.assertTrue(all(source.website.startswith("https://") for source in SOURCES))

    def test_defaults(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(get_settings().briefing_hour, 8)
            self.assertEqual(get_settings().timezone, "Africa/Lagos")

    def test_invalid_hour(self):
        with patch.dict("os.environ", {"BRIEFING_HOUR": "24"}):
            with self.assertRaises(ValueError):
                get_settings()
