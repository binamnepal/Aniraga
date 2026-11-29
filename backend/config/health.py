from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@never_cache
@require_GET
def health(request):
    """Liveness check for uptime monitors and keep-alive pings.

    GET /health            -> fast, touches nothing (won't wake a sleeping database)
    GET /health?db=1       -> also runs SELECT 1 and returns 503 if the database is down
    """
    payload = {"status": "ok"}
    status = 200

    if request.GET.get("db") == "1":
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            payload["database"] = "ok"
        except Exception:
            payload["status"] = "error"
            payload["database"] = "unreachable"
            status = 503

    return JsonResponse(payload, status=status)
