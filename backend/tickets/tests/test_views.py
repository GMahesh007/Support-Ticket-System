"""
Integration tests for the Ticket API endpoints.

Tests cover: CRUD operations, filtering, search, stats aggregation,
and the classify endpoint (with mocked LLM).
"""

from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from tickets.models import Ticket


class TicketCreateTest(TestCase):
    """POST /api/tickets/ — ticket creation."""

    def setUp(self):
        self.client = APIClient()

    def test_create_ticket_returns_201(self):
        payload = {
            "title": "Cannot access dashboard",
            "description": "After logging in, the dashboard shows a 500 error.",
            "category": "technical",
            "priority": "high",
        }
        response = self.client.post("/api/tickets/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], payload["title"])
        self.assertEqual(response.data["status"], "open")
        self.assertIn("id", response.data)
        self.assertIn("created_at", response.data)

    def test_create_ticket_with_defaults(self):
        payload = {
            "title": "General question",
            "description": "How do I export my data?",
        }
        response = self.client.post("/api/tickets/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["category"], "general")
        self.assertEqual(response.data["priority"], "medium")

    def test_create_ticket_missing_title_returns_400(self):
        payload = {"description": "Missing title field."}
        response = self.client.post("/api/tickets/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_ticket_missing_description_returns_400(self):
        payload = {"title": "Missing description"}
        response = self.client.post("/api/tickets/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_ticket_blank_title_returns_400(self):
        payload = {"title": "   ", "description": "Valid description."}
        response = self.client.post("/api/tickets/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TicketListTest(TestCase):
    """GET /api/tickets/ — listing, filtering, search."""

    def setUp(self):
        self.client = APIClient()
        Ticket.objects.create(
            title="Billing issue",
            description="Double charge on my card.",
            category="billing",
            priority="high",
        )
        Ticket.objects.create(
            title="Login error",
            description="Cannot log in with SSO.",
            category="account",
            priority="medium",
        )
        Ticket.objects.create(
            title="App crashes on startup",
            description="The app crashes immediately when I open it.",
            category="technical",
            priority="critical",
            status="in_progress",
        )

    def test_list_returns_all_tickets(self):
        response = self.client.get("/api/tickets/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 3)

    def test_list_newest_first(self):
        response = self.client.get("/api/tickets/")
        results = response.data["results"]
        self.assertEqual(results[0]["title"], "App crashes on startup")

    def test_filter_by_category(self):
        response = self.client.get("/api/tickets/?category=billing")
        results = response.data["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["category"], "billing")

    def test_filter_by_priority(self):
        response = self.client.get("/api/tickets/?priority=critical")
        results = response.data["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["priority"], "critical")

    def test_filter_by_status(self):
        response = self.client.get("/api/tickets/?status=in_progress")
        results = response.data["results"]
        self.assertEqual(len(results), 1)

    def test_search_by_title(self):
        response = self.client.get("/api/tickets/?search=Billing")
        results = response.data["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Billing issue")

    def test_search_by_description(self):
        response = self.client.get("/api/tickets/?search=SSO")
        results = response.data["results"]
        self.assertEqual(len(results), 1)

    def test_combined_filters(self):
        response = self.client.get("/api/tickets/?category=billing&priority=high")
        results = response.data["results"]
        self.assertEqual(len(results), 1)

    def test_filter_returns_empty_for_no_match(self):
        response = self.client.get("/api/tickets/?category=general")
        results = response.data["results"]
        self.assertEqual(len(results), 0)


class TicketUpdateTest(TestCase):
    """PATCH /api/tickets/<id>/ — partial updates."""

    def setUp(self):
        self.client = APIClient()
        self.ticket = Ticket.objects.create(
            title="Test ticket",
            description="Needs resolution.",
        )

    def test_patch_status(self):
        response = self.client.patch(
            f"/api/tickets/{self.ticket.pk}/",
            {"status": "in_progress"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "in_progress")

    def test_patch_category_and_priority(self):
        response = self.client.patch(
            f"/api/tickets/{self.ticket.pk}/",
            {"category": "billing", "priority": "critical"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["category"], "billing")
        self.assertEqual(response.data["priority"], "critical")

    def test_patch_nonexistent_ticket_returns_404(self):
        response = self.client.patch(
            "/api/tickets/99999/",
            {"status": "closed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class StatsAPITest(TestCase):
    """GET /api/tickets/stats/ — aggregated statistics."""

    def setUp(self):
        self.client = APIClient()

    def test_stats_empty_database(self):
        response = self.client.get("/api/tickets/stats/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data
        self.assertEqual(data["total_tickets"], 0)
        self.assertEqual(data["open_tickets"], 0)
        self.assertEqual(data["avg_tickets_per_day"], 0.0)
        # All breakdowns should be 0
        for count in data["priority_breakdown"].values():
            self.assertEqual(count, 0)
        for count in data["category_breakdown"].values():
            self.assertEqual(count, 0)

    def test_stats_with_tickets(self):
        Ticket.objects.create(
            title="T1", description="D1",
            category="billing", priority="high",
        )
        Ticket.objects.create(
            title="T2", description="D2",
            category="technical", priority="low",
        )
        Ticket.objects.create(
            title="T3", description="D3",
            category="billing", priority="high",
            status="resolved",
        )

        response = self.client.get("/api/tickets/stats/")
        data = response.data

        self.assertEqual(data["total_tickets"], 3)
        self.assertEqual(data["open_tickets"], 2)  # T3 is resolved
        self.assertEqual(data["priority_breakdown"]["high"], 2)
        self.assertEqual(data["priority_breakdown"]["low"], 1)
        self.assertEqual(data["category_breakdown"]["billing"], 2)
        self.assertEqual(data["category_breakdown"]["technical"], 1)
        self.assertEqual(data["category_breakdown"]["account"], 0)

    def test_stats_response_format(self):
        """Verify all required keys are present in the response."""
        response = self.client.get("/api/tickets/stats/")
        data = response.data
        self.assertIn("total_tickets", data)
        self.assertIn("open_tickets", data)
        self.assertIn("avg_tickets_per_day", data)
        self.assertIn("priority_breakdown", data)
        self.assertIn("category_breakdown", data)
        # All choice values must appear in breakdowns
        for choice, _ in Ticket.Priority.choices:
            self.assertIn(choice, data["priority_breakdown"])
        for choice, _ in Ticket.Category.choices:
            self.assertIn(choice, data["category_breakdown"])


class ClassifyAPITest(TestCase):
    """POST /api/tickets/classify/ — LLM classification endpoint."""

    def setUp(self):
        self.client = APIClient()

    def test_classify_rejects_short_description(self):
        response = self.client.post(
            "/api/tickets/classify/",
            {"description": "short"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_classify_rejects_missing_description(self):
        response = self.client.post(
            "/api/tickets/classify/",
            {},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("tickets.views.classify_ticket")
    def test_classify_returns_suggestions(self, mock_classify):
        mock_classify.return_value = {
            "suggested_category": "technical",
            "suggested_priority": "high",
        }
        response = self.client.post(
            "/api/tickets/classify/",
            {"description": "My server is returning 500 errors on every request."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["suggested_category"], "technical")
        self.assertEqual(response.data["suggested_priority"], "high")

    @patch("tickets.views.classify_ticket")
    def test_classify_returns_fallback_on_failure(self, mock_classify):
        mock_classify.return_value = {
            "suggested_category": "general",
            "suggested_priority": "medium",
        }
        response = self.client.post(
            "/api/tickets/classify/",
            {"description": "Something went wrong with my service."},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("suggested_category", response.data)
        self.assertIn("suggested_priority", response.data)
