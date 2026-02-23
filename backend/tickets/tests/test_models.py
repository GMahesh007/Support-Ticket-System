"""Unit tests for the Ticket model — field constraints, defaults, ordering."""

from django.test import TestCase

from tickets.models import Ticket


class TicketModelTest(TestCase):
    """Verify Ticket model field constraints and defaults."""

    def test_create_ticket_with_defaults(self):
        """A ticket created with only required fields gets correct defaults."""
        ticket = Ticket.objects.create(
            title="Test issue",
            description="Something is broken and needs fixing.",
        )
        self.assertEqual(ticket.category, Ticket.Category.GENERAL)
        self.assertEqual(ticket.priority, Ticket.Priority.MEDIUM)
        self.assertEqual(ticket.status, Ticket.Status.OPEN)
        self.assertIsNotNone(ticket.created_at)

    def test_create_ticket_with_explicit_values(self):
        """All fields can be set explicitly on creation."""
        ticket = Ticket.objects.create(
            title="Billing dispute",
            description="I was charged twice for my subscription.",
            category=Ticket.Category.BILLING,
            priority=Ticket.Priority.HIGH,
            status=Ticket.Status.IN_PROGRESS,
        )
        self.assertEqual(ticket.category, "billing")
        self.assertEqual(ticket.priority, "high")
        self.assertEqual(ticket.status, "in_progress")

    def test_str_representation(self):
        """The __str__ method includes the ticket ID, title, and status."""
        ticket = Ticket.objects.create(
            title="Login fails",
            description="Cannot log in with correct credentials.",
        )
        result = str(ticket)
        self.assertIn("Login fails", result)
        self.assertIn("Open", result)

    def test_ordering_newest_first(self):
        """Default queryset ordering is by -created_at (newest first)."""
        t1 = Ticket.objects.create(title="First", description="Created first.")
        t2 = Ticket.objects.create(title="Second", description="Created second.")
        tickets = list(Ticket.objects.all())
        self.assertEqual(tickets[0].pk, t2.pk)
        self.assertEqual(tickets[1].pk, t1.pk)

    def test_title_max_length(self):
        """Title field respects max_length=200."""
        field = Ticket._meta.get_field("title")
        self.assertEqual(field.max_length, 200)

    def test_category_choices(self):
        """Category field has the expected choices."""
        expected = {"billing", "technical", "account", "general"}
        actual = {choice[0] for choice in Ticket.Category.choices}
        self.assertEqual(actual, expected)

    def test_priority_choices(self):
        """Priority field has the expected choices."""
        expected = {"low", "medium", "high", "critical"}
        actual = {choice[0] for choice in Ticket.Priority.choices}
        self.assertEqual(actual, expected)

    def test_status_choices(self):
        """Status field has the expected choices."""
        expected = {"open", "in_progress", "resolved", "closed"}
        actual = {choice[0] for choice in Ticket.Status.choices}
        self.assertEqual(actual, expected)
