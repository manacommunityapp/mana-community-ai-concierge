from typing import Dict, Any, Optional
import logging
import httpx
from app.config import settings

logger = logging.getLogger(__name__)


class ActionExecutor:
    _UPSTREAM_ROUTES = {
        "FILE_MAINTENANCE_TICKET": ("POST", "/api/services/work-orders"),
        "BOOK_AMENITY": ("POST", "/api/bookings"),
        "QUERY_DUES": ("GET", "/api/finance/ledger/summary"),
        "CREATE_VISITOR_PASS": ("POST", "/api/visitors/passes"),
    }

    @classmethod
    async def _dispatch_upstream(
        cls,
        intent: str,
        payload: Dict[str, Any],
        community_id: int,
    ) -> Optional[Dict[str, Any]]:
        route = cls._UPSTREAM_ROUTES.get(intent)
        if not route:
            return None
        method, path = route
        url = f"{settings.gateway_base_url.rstrip('/')}{path}"
        headers = {"X-Community-Id": str(community_id)}
        if settings.service_auth_secret:
            headers["X-Service-Secret"] = settings.service_auth_secret
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                if method == "GET":
                    resp = await client.get(url, params=payload, headers=headers)
                else:
                    resp = await client.post(url, json=payload, headers=headers)
                if resp.status_code < 400:
                    return resp.json()
                logger.warning("Upstream action %s failed with HTTP %s", intent, resp.status_code)
                return {"action_name": intent, "status": "UPSTREAM_ERROR", "http_status": resp.status_code}
        except Exception as exc:
            logger.warning("Upstream action %s failed: %s", intent, exc)
            return {"action_name": intent, "status": "UPSTREAM_UNAVAILABLE", "error": str(exc)}

    @classmethod
    async def execute_action(
        cls,
        intent: str,
        params: Dict[str, Any],
        resident_id: int,
        unit_number: str,
        community_id: int
    ) -> Optional[Dict[str, Any]]:
        if settings.live_upstream:
            payload = {**params, "resident_id": resident_id, "unit_number": unit_number, "community_id": community_id}
            return await cls._dispatch_upstream(intent, payload, community_id)

        if intent == "FILE_MAINTENANCE_TICKET":
            ticket_id = f"SR-TKT-{1000 + resident_id}"
            return {
                "action_name": "CREATE_WORK_ORDER",
                "status": "SUCCESS",
                "simulated": True,
                "details": {
                    "ticket_id": ticket_id,
                    "category": params.get("category", "GENERAL"),
                    "assigned_status": "DISPATCHED",
                    "estimated_arrival": "Within 2 hours",
                    "unit_number": unit_number
                }
            }

        elif intent == "BOOK_AMENITY":
            booking_id = f"RES-BK-{500 + resident_id}"
            return {
                "action_name": "RESERVE_AMENITY_SLOT",
                "status": "CONFIRMED",
                "details": {
                    "booking_id": booking_id,
                    "resource": params.get("resource_type", "CLUBHOUSE"),
                    "date": params.get("date", "TODAY"),
                    "slot": "06:00 PM - 07:00 PM",
                    "status": "APPROVED"
                }
            }

        elif intent == "QUERY_DUES":
            return {
                "action_name": "FETCH_ACCOUNT_LEDGER",
                "status": "SUCCESS",
                "details": {
                    "unit_number": unit_number,
                    "outstanding_maintenance": "₹4,250.00",
                    "due_date": "2026-10-15",
                    "status": "PAYMENT_PENDING"
                }
            }

        elif intent == "CREATE_VISITOR_PASS":
            otp_code = "7829"
            return {
                "action_name": "GENERATE_VISITOR_OTP",
                "status": "ACTIVE",
                "details": {
                    "pass_code": otp_code,
                    "valid_until": "Today, 11:59 PM",
                    "gate_mode": "FAST_TRACK_SCAN"
                }
            }

        return None
