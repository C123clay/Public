from django.urls import path
from .views_tv_forwarder import tradingview_forwarder

urlpatterns = [
    path("", tradingview_forwarder),
]
