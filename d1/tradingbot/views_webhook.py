# d1/tradingbot/views_webhook.py
import hmac
import hashlib
import json
import time
from typing import Any, Dict

from django.conf import settings
from django.http import JsonResponse, HttpRequest
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .models import Trade

GLOBAL_SECRET = settings.TRADINGVIEW_WEBHOOK_SECRET
BOT_SECRETS = settings.BOT_WEBHOOK_SECRETS

TIMESTAMP_TOLERANCE = 120  # seconds


def compute_hmac(secret: str, payload: bytes) -> str:
    return hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()


def validate_signature(secret: str, payload: bytes, provided: str) -> bool:
    expected = compute_hmac(secret, payload)
    return hmac.compare_digest(expected, provided)


@csrf_exempt
def tradingview_webhook(request: HttpRequest):
    """Global webhook: /trade/webhook/"""
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    raw_body = request.body
    incoming_sig = request.headers.get("X-Webhook-Signature")

    if not incoming_sig:
        return JsonResponse({"error": "Missing signature header"}, status=401)

    if not validate_signature(GLOBAL_SECRET, raw_body, incoming_sig):
        return JsonResponse({"error": "Invalid signature"}, status=403)

    return _process_payload(raw_body)


@csrf_exempt
def bot_trade_webhook(request: HttpRequest, bot_name: str):
    """Per-bot webhook: /trade/bot/<bot_name>/webhook/"""
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    secret = BOT_SECRETS.get(bot_name)
    if not secret:
        return JsonResponse({"error": f"Unknown bot '{bot_name}'"}, status=404)

    raw_body = request.body
    incoming_sig = request.headers.get("X-Webhook-Signature")

    if not incoming_sig:
        return JsonResponse({"error": "Missing signature header"}, status=401)

    if not validate_signature(secret, raw_body, incoming_sig):
        return JsonResponse({"error": "Invalid signature"}, status=403)

    response = _process_payload(raw_body)

    # If _process_payload returned an error, pass it through
    if response.status_code != 200:
        return response

    # Safely pull "received" back out
    try:
        received = json.loads(response.content.decode("utf-8")).get("received", {})
    except Exception:
        received = {}

    return JsonResponse({"bot": bot_name, "status": "ok", "received": received})


def _process_payload(raw_body: bytes):
    """Shared JSON parsing + timestamp validation + record to DB."""
    try:
        data: Dict[str, Any] = json.loads(raw_body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    ts = data.get("timestamp")
    if ts is None:
        return JsonResponse({"error": "Missing timestamp"}, status=400)

    try:
        ts_f = float(ts)
    except (TypeError, ValueError):
        return JsonResponse({"error": "Invalid timestamp format"}, status=400)

    if abs(time.time() - ts_f) > TIMESTAMP_TOLERANCE:
        return JsonResponse({"error": "Timestamp expired"}, status=408)

    symbol = str(data.get("symbol", "")).strip().upper()

    # If TradingView doesn't send price/quantity, these default to 0
    try:
        price = float(data.get("price", 0))
    except Exception:
        price = 0.0

    try:
        quantity = float(data.get("quantity", 0))
    except Exception:
        quantity = 0.0

    # Write a row to Postgres so we can verify end-to-end
    Trade.objects.create(
        symbol=symbol,
        price=price,
        quantity=quantity,
        trade_time=timezone.now(),
    )

    return JsonResponse({"status": "ok", "received": data})
