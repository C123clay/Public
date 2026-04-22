import hmac
import hashlib
import requests

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

WEBHOOK_SECRET = settings.TRADINGVIEW_WEBHOOK_SECRET
INTERNAL_WEBHOOK_URL = "http://myapp:8000/trade/webhook/"


@csrf_exempt
def tradingview_forwarder(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    raw_body = request.body

    sig = hmac.new(WEBHOOK_SECRET.encode(), raw_body, hashlib.sha256).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": sig,
    }

    try:
        resp = requests.post(
            INTERNAL_WEBHOOK_URL,
            data=raw_body,
            headers=headers,
            timeout=3,
        )
        return JsonResponse(
            {
                "forward_status": resp.status_code,
                "forward_response": resp.text,
            }
        )

    except Exception as exc:
        return JsonResponse(
            {
                "error": "forwarding_failed",
                "details": str(exc),
            },
            status=500,
        )
