import re
from typing import List, Dict, Tuple

# Built-in Community Knowledge Base Documents
COMMUNITY_DOCUMENTS = [
    {
        "id": "doc_clubhouse_rules",
        "title": "Clubhouse & Amenities Timings",
        "category": "amenities",
        "keywords": ["clubhouse", "swimming pool", "gym", "tennis", "badminton", "timing", "hours", "open"],
        "content": (
            "Clubhouse Timings: 06:00 AM - 10:00 PM daily. "
            "Swimming Pool: 06:00 AM - 11:00 AM & 04:00 PM - 09:00 PM. Closed on Mondays for maintenance. "
            "Gymnasium: 05:30 AM - 10:30 PM. Certified trainer present 06:00 AM - 10:00 AM & 05:00 PM - 09:00 PM. "
            "Tennis & Badminton Courts: 06:00 AM - 09:00 PM (booking via Mana Mobile App required)."
        )
    },
    {
        "id": "doc_pet_policy",
        "title": "Community Pet Policy",
        "category": "bylaws",
        "keywords": ["pet", "dog", "cat", "leash", "waste", "barking", "animals"],
        "content": (
            "Pet Guidelines: All pets must be registered on the Mana Resident Portal. "
            "Dogs must be kept on a leash at all times in common areas. "
            "Pet waste must be bagged and disposed of in designated pet waste bins. "
            "Pets are not permitted inside the swimming pool or children's indoor play zone."
        )
    },
    {
        "id": "doc_waste_management",
        "title": "Waste Segregation & Garbage Collection",
        "category": "services",
        "keywords": ["garbage", "waste", "trash", "segregation", "wet", "dry", "e-waste", "collection"],
        "content": (
            "Waste Collection: Daily doorstep collection between 07:30 AM - 09:30 AM. "
            "Mandatory 3-way segregation: Green bin for wet/biodegradable organic waste, "
            "Blue bin for dry recyclables (paper, plastic, cartons), and Red bag for sanitary / hazardous waste. "
            "E-waste bin is located at the Security Main Gate."
        )
    },
    {
        "id": "doc_parking_vehicle",
        "title": "Parking & Vehicle Access Policy",
        "category": "security",
        "keywords": ["parking", "vehicle", "car", "bike", "sticker", "anpr", "visitor parking", "slot"],
        "content": (
            "Resident vehicles must have registered RFID/FASTag/ANPR entry stickers and park in their designated bay. "
            "Speed limit inside the community is 15 km/h. "
            "Visitor parking is strictly limited to 6 hours in designated 'VISITOR' bays and requires guard QR approval."
        )
    },
    {
        "id": "doc_emergency_contacts",
        "title": "Emergency Numbers & Escalation Matrix",
        "category": "emergency",
        "keywords": ["emergency", "fire", "security", "ambulance", "hospital", "police", "guard", "sos", "lift"],
        "content": (
            "Main Security Control Room: +91 80 4000 1111 (Ext. 0). "
            "Facility Manager (9 AM - 6 PM): +91 80 4000 2222. "
            "24x7 Electrician & Plumber Emergency: +91 80 4000 3333. "
            "Lift Breakdown SOS: Direct intercom button in all elevators or +91 80 4000 4444. "
            "Nearest Hospital: Columbia Asia / Manipal Hospital (Emergency: 1066)."
        )
    }
]

class CommunityKnowledgeRetriever:
    @classmethod
    def search(cls, query: str, top_k: int = 2) -> List[Dict]:
        query_words = set(re.findall(r"\w+", query.lower()))
        scored_docs = []
        for doc in COMMUNITY_DOCUMENTS:
            score = 0
            # Keyword match
            for kw in doc["keywords"]:
                if kw in query_words or any(kw in word for word in query_words):
                    score += 3
            # Content word overlap
            content_words = set(re.findall(r"\w+", doc["content"].lower()))
            overlap = len(query_words.intersection(content_words))
            score += overlap

            if score > 0:
                scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_docs[:top_k]]
