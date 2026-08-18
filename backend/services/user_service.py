"""
User Service — manages user types and permissions.

Two user types:
  1. Normal User: Can submit tickets and view similar past tickets
  2. Support Engineer: Can access all functionality
"""

from typing import Literal


class UserService:
    """Manages user roles and permissions."""

    NORMAL_USER = "normal_user"
    SUPPORT_ENGINEER = "support_engineer"

    VALID_ROLES = {NORMAL_USER, SUPPORT_ENGINEER}

    @staticmethod
    def validate_role(role: str) -> bool:
        """Check if role is valid."""
        return role in UserService.VALID_ROLES

    @staticmethod
    def can_view_dashboard(role: str) -> bool:
        """Only Support Engineers can view the dashboard."""
        return role == UserService.SUPPORT_ENGINEER

    @staticmethod
    def can_submit_ticket(role: str) -> bool:
        """Both user types can submit tickets."""
        return role in {UserService.NORMAL_USER, UserService.SUPPORT_ENGINEER}

    @staticmethod
    def can_view_similar_tickets(role: str) -> bool:
        """Both user types can view similar past tickets for their own submission."""
        return role in {UserService.NORMAL_USER, UserService.SUPPORT_ENGINEER}

    @staticmethod
    def can_access_all_tickets(role: str) -> bool:
        """Only Support Engineers can view all tickets."""
        return role == UserService.SUPPORT_ENGINEER

    @staticmethod
    def can_resolve_ticket(role: str) -> bool:
        """Only Support Engineers can resolve tickets and store solutions."""
        return role == UserService.SUPPORT_ENGINEER

    @staticmethod
    def can_run_ai_analysis(role: str) -> bool:
        """Only Support Engineers can run Ollama AI analysis."""
        return role == UserService.SUPPORT_ENGINEER

    @staticmethod
    def can_view_analytics(role: str) -> bool:
        """Only Support Engineers can view analytics."""
        return role == UserService.SUPPORT_ENGINEER


# Module-level singleton
user_service = UserService()
