"""
DRF serializers for the Ticket model and LLM classification endpoint.

Serializers handle validation at the API boundary — field constraints,
blank checks, and input sanitization before data reaches the view layer.
"""

from rest_framework import serializers

from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):
    """Serializer for creating, listing, and updating tickets."""

    class Meta:
        model = Ticket
        fields = [
            "id",
            "title",
            "description",
            "category",
            "priority",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_title(self, value: str) -> str:
        """Ensure the title is not blank or whitespace-only."""
        stripped = value.strip()
        if not stripped:
            raise serializers.ValidationError("Title must not be blank.")
        return stripped

    def validate_description(self, value: str) -> str:
        """Ensure the description is not blank or whitespace-only."""
        stripped = value.strip()
        if not stripped:
            raise serializers.ValidationError("Description must not be blank.")
        return stripped


class ClassifyRequestSerializer(serializers.Serializer):
    """Validates the input payload for the /classify/ endpoint."""

    description = serializers.CharField(
        min_length=10,
        help_text="The ticket description to classify. Must be at least 10 characters.",
    )

    def validate_description(self, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 10:
            raise serializers.ValidationError(
                "Description must be at least 10 characters for meaningful classification."
            )
        return stripped
