"""URL routing for the tickets API using DRF's DefaultRouter."""

from rest_framework.routers import DefaultRouter

from .views import TicketViewSet

router = DefaultRouter()
router.register(r"", TicketViewSet, basename="ticket")

urlpatterns = router.urls
