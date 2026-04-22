from django.urls import path
from .views import home, debug_view
from django.urls import include

urlpatterns = [
    path("", home),
    path("debug/", debug_view),
    path("trade/webhook/", include("d1.tradingbot.webhook_urls")),
    path("trade/tv/", include("d1.tradingbot.forwarder_urls")),
]
