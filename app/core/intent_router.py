import re
from typing import Dict, Any, Tuple, Optional

class IntentClassifier:
    @classmethod
    def classify_and_extract(cls, message: str) -> Tuple[str, float, Dict[str, Any]]:
        text = message.lower()
        
        # 1. Maintenance / Ticket Filing Intent
        # E.g. "My tap is leaking", "Electric fuse tripped in hall", "Book a plumber"
        maintenance_keywords = ["plumber", "leak", "tap", "electrician", "fuse", "ac repair", "carpenter", "pipe", "seepage", "pest control", "maintenance request", "repair"]
        if any(kw in text for kw in maintenance_keywords):
            category = "PLUMBING" if any(w in text for w in ["plumber", "leak", "tap", "pipe", "seepage"]) else                        "ELECTRICAL" if any(w in text for w in ["electrician", "fuse", "power", "switch", "light"]) else                        "CARPENTRY" if "carpenter" in text else "GENERAL"
            return "FILE_MAINTENANCE_TICKET", 0.95, {
                "category": category,
                "description": message,
                "urgency": "HIGH" if any(w in text for w in ["urgent", "emergency", "immediately", "flooding"]) else "MEDIUM"
            }
            
        # 2. Amenity Booking Intent
        # E.g. "Can I book badminton court for tomorrow", "Book swimming pool slot", "Clubhouse hall booking"
        booking_keywords = ["book", "reserve", "slot", "court", "party hall", "badminton", "tennis", "squash"]
        if any(w in text for w in ["book", "reserve", "slot"]) and any(w in text for w in ["court", "hall", "badminton", "tennis", "clubhouse", "gym"]):
            resource = "BADMINTON_COURT" if "badminton" in text else                        "TENNIS_COURT" if "tennis" in text else                        "PARTY_HALL" if "hall" in text else "CLUBHOUSE"
            return "BOOK_AMENITY", 0.90, {
                "resource_type": resource,
                "date": "TOMORROW" if "tomorrow" in text else "TODAY"
            }

        # 3. Dues & Account Balance Intent
        # E.g. "What is my maintenance balance?", "How much do I owe for electricity bill?"
        dues_keywords = ["dues", "maintenance fee", "bill", "balance", "how much do i owe", "pending payment", "ledger"]
        if any(kw in text for kw in dues_keywords):
            return "QUERY_DUES", 0.92, {}

        # 4. Visitor / Guest Pass Intent
        # E.g. "Create pass for my guest Amit", "Visitor coming at 5pm", "Guest entry"
        visitor_keywords = ["visitor", "guest", "delivery", "cab", "maid entry", "entry pass"]
        if any(kw in text for kw in visitor_keywords):
            return "CREATE_VISITOR_PASS", 0.88, {"guest_name": "Guest"}

        # 5. FAQ / Bylaws Knowledge Search (Default RAG)
        return "COMMUNITY_KNOWLEDGE_QUERY", 0.85, {}
