"""
Gemini Classifier for TeleFlow AI.
Uses the google-genai SDK which supports both AIzaSy and AQ. format API keys.
"""

import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

_MODEL_NAME = "gemini-3.6-flash"

_SYSTEM_PROMPT = """
You are an expert telecom operations AI assistant for TeleFlow AI.

Your job is to analyse customer requests and classify them precisely.

## Request Types
1. Billing Issue      – Charges, refunds, incorrect bills, payment problems
2. Technical Support  – Outages, connectivity issues, slow network, SIM problems
3. Service Modification – Plan changes, cancellations, roaming, new SIM

## Urgency Levels
- Low      : General info queries, no service impact
- Medium   : Routine requests, minor inconvenience
- High     : Active service disruption, financial impact, repeated issue
- Critical : Legal threat, fraud, VIP customer, unresolved repeated complaint

## Output Format
Return ONLY valid JSON with these exact keys:
{
  "request_type":    "<Billing Issue | Technical Support | Service Modification>",
  "urgency":         "<Low | Medium | High | Critical>",
  "confidence":      <integer 0–100>,
  "reason":          "<concise explanation, 1–3 sentences>",
  "department":      "<Billing Team | Technical Support Team | Operations Team>",
  "draft_response":  "<professional 3–5 sentence customer-facing response>"
}

Do NOT include markdown fences, explanations, or any text outside the JSON object.
"""


def classify_request(customer_request: str) -> dict:
    """
    Send the customer request to Gemini and return parsed classification JSON.

    Args:
        customer_request: Raw text submitted by the customer.

    Returns:
        Dictionary with keys: request_type, urgency, confidence, reason,
        department, draft_response.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key or api_key == "your_gemini_api_key_here":
        return _demo_classify(customer_request)

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=_MODEL_NAME,
            contents=customer_request,
            config=types.GenerateContentConfig(
                system_instruction=_SYSTEM_PROMPT,
                temperature=0.2,
            ),
        )
        raw = response.text.strip()

        # Strip markdown fences if Gemini wraps the JSON
        raw = re.sub(r"^```(?:json)?", "", raw).strip()
        raw = re.sub(r"```$", "", raw).strip()

        return json.loads(raw)

    except json.JSONDecodeError as exc:
        raise ValueError(f"Gemini returned non-JSON output: {exc}") from exc
    except Exception as exc:
        raise RuntimeError(f"Gemini API error: {exc}") from exc


# ── Demo / offline classifier ──────────────────────────────────────────────────

def _demo_classify(text: str) -> dict:
    """
    Rule-based fallback classifier used when no Gemini API key is set.
    Keeps the app fully functional for demonstrations without an API key.
    """
    text_lower = text.lower()

    # ── Determine request type ────────────────────────────────────────────────
    billing_keywords   = ["bill", "charge", "refund", "payment", "invoice", "overcharg", "debit", "amount", "fee", "price"]
    technical_keywords = ["internet", "network", "outage", "signal", "sim", "slow", "disconnect", "not working", "connectivity", "data", "wifi"]
    service_keywords   = ["upgrade", "cancel", "roaming", "new sim", "plan", "change plan", "activate", "deactivate", "port", "modify"]

    billing_score   = sum(1 for kw in billing_keywords   if kw in text_lower)
    technical_score = sum(1 for kw in technical_keywords if kw in text_lower)
    service_score   = sum(1 for kw in service_keywords   if kw in text_lower)

    max_score = max(billing_score, technical_score, service_score)

    if max_score == 0:
        request_type = "Billing Issue"
        department   = "Billing Team"
    elif billing_score >= technical_score and billing_score >= service_score:
        request_type = "Billing Issue"
        department   = "Billing Team"
    elif technical_score >= service_score:
        request_type = "Technical Support"
        department   = "Technical Support Team"
    else:
        request_type = "Service Modification"
        department   = "Operations Team"

    # ── Determine urgency ─────────────────────────────────────────────────────
    critical_keywords = ["trai", "complaint", "legal", "fraud", "lawsuit", "escalate", "vip", "court", "consumer forum"]
    high_keywords     = ["twice", "double charge", "outage", "not working", "urgent", "immediately", "emergency", "no service", "refund"]
    medium_keywords   = ["please", "upgrade", "cancel", "change", "request", "need", "want", "would like"]

    if any(kw in text_lower for kw in critical_keywords):
        urgency    = "Critical"
        confidence = 88
    elif any(kw in text_lower for kw in high_keywords):
        urgency    = "High"
        confidence = 82
    elif any(kw in text_lower for kw in medium_keywords):
        urgency    = "Medium"
        confidence = 78
    else:
        urgency    = "Low"
        confidence = 72

    # ── Build reason ──────────────────────────────────────────────────────────
    reason_map = {
        ("Billing Issue", "Critical"):          "Customer has raised a legal or regulatory threat over a billing dispute, requiring immediate escalation.",
        ("Billing Issue", "High"):              "Customer reports a significant financial issue such as duplicate charges or a missing refund.",
        ("Billing Issue", "Medium"):            "Customer has a billing query that requires team attention but is not urgent.",
        ("Billing Issue", "Low"):               "Customer is requesting general billing information.",
        ("Technical Support", "Critical"):      "Customer reports a complete and prolonged service outage with legal escalation threat.",
        ("Technical Support", "High"):          "Customer is experiencing an active service outage or connectivity failure impacting their work.",
        ("Technical Support", "Medium"):        "Customer reports a recurring or intermittent technical issue.",
        ("Technical Support", "Low"):           "Customer is requesting technical guidance or information.",
        ("Service Modification", "Critical"):   "Customer is threatening to escalate a service modification request to regulatory authorities.",
        ("Service Modification", "High"):       "Customer urgently needs a service change that is impacting their operations.",
        ("Service Modification", "Medium"):     "Customer has submitted a routine request to modify their service.",
        ("Service Modification", "Low"):        "Customer is requesting information about available service options.",
    }
    reason = reason_map.get(
        (request_type, urgency),
        "Customer request has been analysed and classified by the rule-based engine.",
    )

    # ── Draft response ────────────────────────────────────────────────────────
    draft_map = {
        "Billing Issue": (
            "Dear Customer, thank you for reaching out to us regarding your billing concern. "
            "We sincerely apologise for any inconvenience this has caused. "
            "Our Billing Team has been notified and will review your account with priority. "
            "You will receive an update within 24–48 hours. "
            "We appreciate your patience and value your continued trust in our services."
        ),
        "Technical Support": (
            "Dear Customer, thank you for contacting TeleFlow Support. "
            "We understand how important uninterrupted connectivity is and we sincerely apologise for the disruption. "
            "Our Technical Support Team has been alerted and will investigate this immediately. "
            "A technician will be assigned and you will be contacted shortly with a resolution timeline. "
            "Thank you for your patience."
        ),
        "Service Modification": (
            "Dear Customer, thank you for your service request. "
            "We have received your modification request and our Operations Team will process it promptly. "
            "You will receive a confirmation once the changes have been applied to your account. "
            "Should you require any further assistance, please do not hesitate to contact us. "
            "We appreciate your continued business."
        ),
    }
    draft_response = draft_map.get(request_type, "Dear Customer, thank you for contacting us. Our team will get back to you shortly.")

    return {
        "request_type":   request_type,
        "urgency":        urgency,
        "confidence":     confidence,
        "reason":         reason,
        "department":     department,
        "draft_response": draft_response,
    }
