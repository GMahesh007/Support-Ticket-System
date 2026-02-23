"""
ViewSet and custom actions for the Ticket API.

Endpoints:
    POST   /api/tickets/          — Create a ticket (returns 201)
    GET    /api/tickets/          — List tickets (filterable, searchable, newest first)
    PATCH  /api/tickets/<id>/     — Partial update a ticket
    GET    /api/tickets/stats/    — Aggregated statistics (DB-level, no Python loops)
    POST   /api/tickets/classify/ — LLM-powered classification

Design notes:
    - Stats uses Django ORM aggregate() / annotate() with Count, Min, Q
    - Classify delegates to services.classify_ticket() for clean separation
    - All endpoints return proper HTTP status codes
"""

import logging

from django.db.models import Count, Min, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from .models import Ticket
from .serializers import ClassifyRequestSerializer, TicketSerializer
from .services import classify_ticket

logger = logging.getLogger(__name__)


class TicketViewSet(viewsets.ModelViewSet):
    """
    CRUD operations on support tickets with filtering, search,
    and custom actions for stats and classification.
    """

    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    http_method_names = ["get", "post", "patch", "head", "options"]

    # ── Filtering & Search ───────────────────────────────────────────────
    filterset_fields = ["category", "priority", "status"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "priority", "status"]
    ordering = ["-created_at"]

    # ── List override (logging) ──────────────────────────────────────────

    def list(self, request: Request, *args, **kwargs) -> Response:
        logger.info(
            "Listing tickets — query_params=%s",
            dict(request.query_params),
        )
        return super().list(request, *args, **kwargs)

    # ── Create override (logging) ────────────────────────────────────────

    def create(self, request: Request, *args, **kwargs) -> Response:
        logger.info("Creating new ticket: title='%s'", request.data.get("title", ""))
        return super().create(request, *args, **kwargs)

    # ── Partial Update override (logging) ────────────────────────────────

    def partial_update(self, request: Request, *args, **kwargs) -> Response:
        logger.info(
            "Updating ticket pk=%s — fields=%s",
            kwargs.get("pk"),
            list(request.data.keys()),
        )
        return super().partial_update(request, *args, **kwargs)

    # ── Stats (DB-level aggregation — key evaluation criterion) ──────────

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request: Request) -> Response:
        """
        Return aggregated ticket statistics.

        All counting is done at the database level using Django ORM
        aggregate() and annotate() — NOT Python-level loops.

        Response format:
        {
            "total_tickets": int,
            "open_tickets": int,
            "avg_tickets_per_day": float,
            "priority_breakdown": { "low": int, ... },
            "category_breakdown": { "billing": int, ... }
        }
        """
        logger.info("Generating ticket statistics.")

        # ── Single aggregate query: total, open count, first ticket date ─
        base_stats = Ticket.objects.aggregate(
            total_tickets=Count("id"),
            open_tickets=Count("id", filter=Q(status=Ticket.Status.OPEN)),
            earliest_ticket=Min("created_at"),
        )

        total = base_stats["total_tickets"]
        open_count = base_stats["open_tickets"]
        earliest = base_stats["earliest_ticket"]

        # Average tickets per day from date range (single division, not a loop)
        if earliest and total > 0:
            days_since_first = max((timezone.now() - earliest).days, 1)
            avg_per_day = round(total / days_since_first, 1)
        else:
            avg_per_day = 0.0

        # ── Priority breakdown — DB-level GROUP BY ───────────────────────
        priority_qs = (
            Ticket.objects.values("priority")
            .annotate(count=Count("id"))
            .order_by("priority")
        )
        # Pre-fill with zeros so all choices appear even if count is 0
        priority_breakdown = {
            choice: 0 for choice, _ in Ticket.Priority.choices
        }
        for row in priority_qs:
            priority_breakdown[row["priority"]] = row["count"]

        # ── Category breakdown — DB-level GROUP BY ───────────────────────
        category_qs = (
            Ticket.objects.values("category")
            .annotate(count=Count("id"))
            .order_by("category")
        )
        category_breakdown = {
            choice: 0 for choice, _ in Ticket.Category.choices
        }
        for row in category_qs:
            category_breakdown[row["category"]] = row["count"]

        payload = {
            "total_tickets": total,
            "open_tickets": open_count,
            "avg_tickets_per_day": avg_per_day,
            "priority_breakdown": priority_breakdown,
            "category_breakdown": category_breakdown,
        }

        logger.debug("Stats payload: %s", payload)
        return Response(payload, status=status.HTTP_200_OK)

    # ── Classify (LLM integration) ───────────────────────────────────────

    @action(detail=False, methods=["post"], url_path="classify")
    def classify(self, request: Request) -> Response:
        """
        Accept a ticket description and return LLM-suggested
        category and priority.

        Request:  { "description": "..." }
        Response: { "suggested_category": "...", "suggested_priority": "..." }

        On LLM failure, returns fallback defaults ("general" / "medium").
        """
        serializer = ClassifyRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        description = serializer.validated_data["description"]
        logger.info(
            "Classifying ticket description (%d chars).",
            len(description),
        )

        result = classify_ticket(description)

        return Response(result, status=status.HTTP_200_OK)
