# d1/urls.py
"""
URL configuration for d1 project.
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.db import connections
from django.db.utils import OperationalError

from d1.tradingbot import views_webhook  # <-- correct import


def health_check(request):
    """Simple health check used by CI and Traefik."""
    try:
        connections["default"].cursor()
        db_status = "ok"
    except OperationalError:
        db_status = "error"

    return JsonResponse({"status": "ok", "database": db_status})


urlpatterns = [
    path("admin/", admin.site.urls),
    # TradingView → forwarder
    path("trade/tv/", include("d1.tradingbot.forwarder_urls")),
    # Original secure webhook (global)
    path("trade/webhook/", views_webhook.tradingview_webhook, name="trade_webhook"),
    # New multi-bot webhooks
    path(
        "trade/bot/<str:bot_name>/webhook/",
        views_webhook.bot_trade_webhook,
        name="bot_trade_webhook",
    ),
    # Health endpoint
    path("health/", health_check),
    # Prometheus
    path("", include("django_prometheus.urls")),
    # Other tradingbot URLs
    path("", include("d1.tradingbot.urls")),
]
