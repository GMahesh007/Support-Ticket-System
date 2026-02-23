"""
Ticket model with database-level constraints enforced via field definitions.

All choices use Django's TextChoices for type safety and DRY access
across serializers, views, and the LLM service layer.
"""

from django.db import models


class Ticket(models.Model):
    """Represents a support ticket submitted by a user."""

    # ── Choice enumerations ──────────────────────────────────────────────
    class Category(models.TextChoices):
        BILLING = "billing", "Billing"
        TECHNICAL = "technical", "Technical"
        ACCOUNT = "account", "Account"
        GENERAL = "general", "General"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    # ── Fields ───────────────────────────────────────────────────────────
    title = models.CharField(
        max_length=200,
        help_text="Brief summary of the issue.",
    )
    description = models.TextField(
        help_text="Full problem description provided by the user.",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.GENERAL,
        help_text="Auto-suggested by the LLM; user can override.",
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        help_text="Auto-suggested by the LLM; user can override.",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        help_text="Current ticket lifecycle status.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the ticket was created.",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "ticket"
        verbose_name_plural = "tickets"

    def __str__(self) -> str:
        return f"[{self.pk}] {self.title} ({self.get_status_display()})"
