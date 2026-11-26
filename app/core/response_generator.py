from typing import Dict, Any, List, Optional
from app.core.knowledge_base import CommunityKnowledgeRetriever
from app.core.intent_router import IntentClassifier
from app.core.action_executor import ActionExecutor
from datetime import datetime, timezone

class ConciergeBrain:
    @classmethod
    async def process_chat(
        cls,
        resident_id: int,
        unit_number: str,
        community_id: int,
        message: str,
        history: Optional[List] = None
    ) -> Dict[str, Any]:
        intent, confidence, params = IntentClassifier.classify_and_extract(message)
        sources_referenced = []
        action_taken = None
        reply = ""

        if intent == "FILE_MAINTENANCE_TICKET":
            action_res = await ActionExecutor.execute_action(intent, params, resident_id, unit_number, community_id)
            action_taken = action_res
            tkt_id = action_res["details"]["ticket_id"]
            cat = action_res["details"]["category"]
            reply = (
                f"I have created a priority maintenance request ({tkt_id}) for your unit {unit_number}. "
                f"A certified {cat.lower()} technician has been dispatched and is scheduled to arrive within 2 hours."
            )

        elif intent == "BOOK_AMENITY":
            action_res = await ActionExecutor.execute_action(intent, params, resident_id, unit_number, community_id)
            action_taken = action_res
            bk_id = action_res["details"]["booking_id"]
            res = action_res["details"]["resource"].replace("_", " ").title()
            slot = action_res["details"]["slot"]
            reply = f"Your reservation for the {res} ({slot}) has been confirmed (Booking ID: {bk_id}). A QR gate pass is ready in your app."

        elif intent == "QUERY_DUES":
            action_res = await ActionExecutor.execute_action(intent, params, resident_id, unit_number, community_id)
            action_taken = action_res
            amt = action_res["details"]["outstanding_maintenance"]
            due = action_res["details"]["due_date"]
            reply = f"Unit {unit_number} has an outstanding maintenance balance of {amt} due on {due}. You can pay instantly via UPI or Mana Wallet."

        elif intent == "CREATE_VISITOR_PASS":
            action_res = await ActionExecutor.execute_action(intent, params, resident_id, unit_number, community_id)
            action_taken = action_res
            otp = action_res["details"]["pass_code"]
            reply = f"Visitor entry pass generated! Share 4-digit code **{otp}** with your guest for fast-track boom barrier access."

        else:
            # Fallback to RAG Knowledge Search
            docs = CommunityKnowledgeRetriever.search(message, top_k=2)
            if docs:
                sources_referenced = [d["title"] for d in docs]
                joined_content = " ".join([d["content"] for d in docs])
                reply = f"{joined_content}"
            else:
                reply = "I'm here to help! You can ask about clubhouse timings, pet rules, maintenance requests, or pending dues."

        return {
            "reply": reply,
            "intent_detected": intent,
            "confidence": confidence,
            "sources_referenced": sources_referenced,
            "action_taken": action_taken,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
