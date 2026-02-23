"""
Unit tests for the LLM classification service.

All Anthropic API calls are mocked — no real API key needed for tests.
Tests cover: success, missing key, invalid JSON, invalid values, API errors.
"""

from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings

from tickets.services import FALLBACK_RESULT, classify_ticket


class ClassifyTicketServiceTest(TestCase):
    """Test classify_ticket with mocked Anthropic client."""

    @override_settings(ANTHROPIC_API_KEY="")
    def test_missing_api_key_returns_fallback(self):
        """When no API key is configured, return safe defaults."""
        result = classify_ticket("Some long enough description here for testing.")
        self.assertEqual(result, FALLBACK_RESULT)

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_successful_classification(self, mock_anthropic_cls):
        """A valid LLM response is parsed and returned correctly."""
        mock_response = MagicMock()
        mock_response.content = [
            MagicMock(text='{"category": "billing", "priority": "high"}')
        ]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("I was charged twice for my subscription last month.")
        self.assertEqual(result["suggested_category"], "billing")
        self.assertEqual(result["suggested_priority"], "high")

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_technical_classification(self, mock_anthropic_cls):
        """Technical issue is classified correctly."""
        mock_response = MagicMock()
        mock_response.content = [
            MagicMock(text='{"category": "technical", "priority": "critical"}')
        ]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("The entire application is down, 500 errors everywhere.")
        self.assertEqual(result["suggested_category"], "technical")
        self.assertEqual(result["suggested_priority"], "critical")

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_invalid_json_returns_fallback(self, mock_anthropic_cls):
        """If the LLM returns non-JSON, fallback values are returned."""
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Sorry, I cannot classify this.")]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("Some description that triggers bad response.")
        self.assertEqual(result, FALLBACK_RESULT)

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_invalid_category_falls_back_to_general(self, mock_anthropic_cls):
        """If the LLM returns an invalid category, it falls back to 'general'."""
        mock_response = MagicMock()
        mock_response.content = [
            MagicMock(text='{"category": "unknown_category", "priority": "low"}')
        ]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("Weird category test description for validation.")
        self.assertEqual(result["suggested_category"], "general")
        self.assertEqual(result["suggested_priority"], "low")

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_invalid_priority_falls_back_to_medium(self, mock_anthropic_cls):
        """If the LLM returns an invalid priority, it falls back to 'medium'."""
        mock_response = MagicMock()
        mock_response.content = [
            MagicMock(text='{"category": "technical", "priority": "urgent"}')
        ]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("Priority test with invalid priority value here.")
        self.assertEqual(result["suggested_category"], "technical")
        self.assertEqual(result["suggested_priority"], "medium")

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_api_timeout_returns_fallback(self, mock_anthropic_cls):
        """On API timeout, fallback values are returned."""
        import anthropic as anthropic_module

        mock_client = MagicMock()
        mock_client.messages.create.side_effect = anthropic_module.APITimeoutError(
            request=MagicMock()
        )
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("This will timeout during API call testing.")
        self.assertEqual(result, FALLBACK_RESULT)

    @override_settings(ANTHROPIC_API_KEY="test-key")
    @patch("tickets.services.anthropic.Anthropic")
    def test_api_error_returns_fallback(self, mock_anthropic_cls):
        """On generic API error, fallback values are returned."""
        import anthropic as anthropic_module

        mock_client = MagicMock()
        mock_client.messages.create.side_effect = anthropic_module.APIError(
            message="Server error",
            request=MagicMock(),
            body=None,
        )
        mock_anthropic_cls.return_value = mock_client

        result = classify_ticket("This will cause an API error during testing.")
        self.assertEqual(result, FALLBACK_RESULT)
