# d1/tradingbot/views.py
from django.http import HttpResponse


def home(request):
    return HttpResponse("Welcome to the TradingBot Home!")


def debug_view(request):
    print(f"Host received: {request.get_host()}")
