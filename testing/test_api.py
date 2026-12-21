import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import api


class TestAPI(unittest.TestCase):

    def test_parse_valid_feedback(self):
        response = {"feedback": "RYGRR"}

        result = api.parse_feedback(response)

        self.assertEqual(result, "RYGRR")

    def test_parse_invalid_feedback(self):
        response = {"feedback": "ABC"}

        with self.assertRaises(ValueError):
            api.parse_feedback(response)

    def test_parse_missing_feedback(self):
        response = {}

        with self.assertRaises(ValueError):
            api.parse_feedback(response)

    def test_submit_guess_invalid_length(self):
        session = requests.Session()

        with self.assertRaises(ValueError):
            api.submit_guess("test_id", "ABC", session)

    def test_submit_guess_invalid_characters(self):
        session = requests.Session()

        with self.assertRaises(ValueError):
            api.submit_guess("test_id", "AB12C", session)

    @patch("requests.Session.post")
    def test_register_bot(self, mock_post):
        mock_response = Mock()
        mock_response.json.return_value = {"id": "123"}
        mock_response.raise_for_status.return_value = None

        mock_post.return_value = mock_response

        bot_id, session = api.register_bot()

        self.assertEqual(bot_id, "123")
        self.assertIsInstance(session, requests.Session)

    @patch("requests.Session.post")
    def test_create_game(self, mock_post):
        mock_response = Mock()
        mock_response.json.return_value = {"message": "Game created"}
        mock_response.raise_for_status.return_value = None

        mock_post.return_value = mock_response

        session = requests.Session()
        result = api.create_game("123", session)

        self.assertEqual(result["message"], "Game created")


if __name__ == "__main__":
    unittest.main()
