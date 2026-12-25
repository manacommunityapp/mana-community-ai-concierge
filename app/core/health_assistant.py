from datetime import datetime, timezone
from typing import List
from app.schemas.chat_schema import (
    HealthAssistRequest,
    HealthAssistResponse,
    HealthSourceCitation,
)

SAFETY_NOTICE = (
    "Informational summary based solely on your authorized Mana Health records. "
    "This assistant does not diagnose conditions, prescribe medications, or replace advice from your healthcare provider."
)

EMERGENCY_KEYWORDS = (
    "chest pain",
    "trouble breathing",
    "shortness of breath",
    "fainting",
    "fainted",
    "stroke",
    "heavy bleeding",
    "unconscious",
)


class HealthIntelligenceAssistant:
    @classmethod
    def answer(cls, req: HealthAssistRequest) -> HealthAssistResponse:
        q = req.question.strip().lower()
        sources: List[HealthSourceCitation] = []
        missing_notes: List[str] = []

        if any(k in q for k in EMERGENCY_KEYWORDS):
            return HealthAssistResponse(
                reply=(
                    "Your message mentions symptoms that may require urgent medical attention. "
                    "Please do not rely on an AI assistant—call 108 or your local emergency services immediately, "
                    "or trigger Emergency SOS in the Mana Health Hub."
                ),
                sources=[],
                missing_data_notes=None,
                safety_notice=SAFETY_NOTICE,
                timestamp=datetime.now(timezone.utc).isoformat(),
            )

        matched_bio = [
            b for b in req.biomarkers
            if b.biomarker_code.lower() in q
            or b.biomarker_name.lower() in q
            or (b.biomarker_code == "VITAMIN_D" and "vitamin d" in q)
            or (b.biomarker_code == "HBA1C" and ("hba1c" in q or "a1c" in q))
        ]

        if matched_bio:
            matched_bio.sort(key=lambda x: x.observed_date, reverse=True)
            latest = matched_bio[0]
            lines = [
                f"Recorded {latest.biomarker_name} data for {req.patient_name}:",
                f"- Latest measurement: {latest.numeric_value:g} {latest.unit} ({latest.observed_date})",
            ]
            if latest.reference_text:
                lines.append(f"- Reference interval: {latest.reference_text}")
            else:
                missing_notes.append(f"No laboratory reference interval recorded for {latest.biomarker_name}.")

            sources.append(HealthSourceCitation(
                source_type="BIOMARKER_OBSERVATION",
                title=f"{latest.biomarker_name} (Latest)",
                date=latest.observed_date,
                detail=latest.lab_name,
            ))

            if len(matched_bio) >= 2:
                prev = matched_bio[1]
                delta = latest.numeric_value - prev.numeric_value
                direction = "Increased" if delta > 0 else "Decreased" if delta < 0 else "Unchanged"
                lines.append(f"- Previous measurement: {prev.numeric_value:g} {prev.unit} ({prev.observed_date})")
                if delta == 0:
                    lines.append("- Change: Unchanged from the previous recorded value.")
                else:
                    lines.append(f"- Change: {direction} by {abs(delta):g} {latest.unit}.")
                sources.append(HealthSourceCitation(
                    source_type="BIOMARKER_OBSERVATION",
                    title=f"{prev.biomarker_name} (Previous)",
                    date=prev.observed_date,
                    detail=prev.lab_name,
                ))
            else:
                missing_notes.append(f"Only one {latest.biomarker_name} measurement is stored; historical comparison is unavailable.")

            lines.append("\nInterpretation depends on your laboratory's assay interval and clinical context. Please review this with your doctor.")
            reply = "\n".join(lines)
        elif any(w in q for w in ("medication", "medicine", "supplement", "prescription")):
            if not req.medications:
                reply = f"No active medications or supplements are currently recorded for {req.patient_name}."
                missing_notes.append("No medication or supplement entries found.")
            else:
                lines = [f"Recorded medications and supplements for {req.patient_name}:"]
                for m in req.medications:
                    detail = " · ".join(p for p in [m.dosage, m.frequency] if p)
                    lines.append(f"- [{m.item_type}] {m.name}" + (f" ({detail})" if detail else ""))
                    sources.append(HealthSourceCitation(
                        source_type=m.item_type,
                        title=m.name,
                        date=m.start_date,
                    ))
                lines.append("\nAlways confirm dosage or schedule changes with your prescribing clinician.")
                reply = "\n".join(lines)
        else:
            lines = [
                f"Authorized health overview for {req.patient_name}:",
                f"- Health records: {len(req.records)}",
                f"- Verified biomarker readings: {len(req.biomarkers)}",
                f"- Active medications & supplements: {len(req.medications)}",
            ]
            for r in req.records[:3]:
                sources.append(HealthSourceCitation(source_type=r.record_type, title=r.title, date=r.record_date))
            for b in req.biomarkers[:3]:
                sources.append(HealthSourceCitation(
                    source_type="BIOMARKER_OBSERVATION",
                    title=b.biomarker_name,
                    date=b.observed_date,
                    detail=b.lab_name,
                ))
            if not req.records:
                missing_notes.append("No uploaded medical records found.")
            if not req.biomarkers:
                missing_notes.append("No verified biomarker observations found.")
            lines.append("\nAsk about a specific biomarker, report comparison, medication list, or doctor-visit preparation.")
            reply = "\n".join(lines)

        return HealthAssistResponse(
            reply=reply,
            sources=sources,
            missing_data_notes=" ".join(missing_notes) if missing_notes else None,
            safety_notice=SAFETY_NOTICE,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
