# d1/tradingbot/webhook_urls.py

from django.urls import path
from .views_webhook import tradingview_webhook

urlpatterns = [
    path("", tradingview_webhook, name="tradingview_webhook"),
]
