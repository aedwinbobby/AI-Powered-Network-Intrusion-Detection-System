"""
AI Insight Service: generates analysis text, MITRE ATT&CK mappings,
and risk assessments based on predictions.
"""

import random

from backend.app.schemas.predict import AIInsight
from backend.app.utils.constants import ATTACK_TYPE_INFO, MITRE_ATTACK_MAP


def generate_insight(
    attack_category: str,
    attack_type: str,
    confidence: float,
    source_ip: str = None,
) -> AIInsight:
    """
    Generate AI-powered analysis for a prediction.

    Args:
        attack_category: Category from ML model (DoS, Probe, R2L, U2R, Normal).
        attack_type: User-friendly attack type name.
        confidence: Prediction confidence score.
        source_ip: Source IP address.

    Returns:
        AIInsight with summary, risk level, MITRE mapping, and mitigation.
    """
    mitre = MITRE_ATTACK_MAP.get(attack_category, MITRE_ATTACK_MAP["Normal"])
    attack_info = ATTACK_TYPE_INFO.get(attack_type, {})

    # Determine risk level
    if confidence >= 0.95:
        risk_level = "Critical"
    elif confidence >= 0.85:
        risk_level = "High"
    elif confidence >= 0.70:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # Generate summary text
    if attack_category == "Normal":
        summary = (
            f"Traffic analysis indicates normal network activity with "
            f"{confidence * 100:.1f}% confidence. No indicators of compromise detected."
        )
    else:
        source_text = f" originating from {source_ip}" if source_ip else ""
        description = attack_info.get("description", f"a {attack_type} attack")
        summary = (
            f"🚨 This traffic pattern resembles {description}{source_text} "
            f"with {confidence * 100:.1f}% confidence. "
            f"The detected behavior aligns with MITRE ATT&CK technique "
            f"{mitre['technique_id']} ({mitre['technique_name']}), "
            f"categorized under the '{mitre['tactic']}' tactic."
        )

    # Recommended actions
    if attack_category == "Normal":
        actions = [
            "Continue standard monitoring",
            "No immediate action required",
        ]
    else:
        actions = [
            f"Investigate traffic from {source_ip or 'source'} immediately",
            f"Review {mitre['tactic']} indicators in SIEM logs",
            "Escalate to SOC Tier 2 if confirmed",
            "Document findings in incident response system",
            f"Apply mitigation: {mitre['mitigation'][0]}" if mitre.get("mitigation") else "Review network policies",
        ]

    return AIInsight(
        summary=summary,
        risk_level=risk_level,
        recommended_actions=actions,
        mitre_technique_id=mitre.get("technique_id", "N/A"),
        mitre_technique_name=mitre.get("technique_name", "Unknown"),
        mitre_tactic=mitre.get("tactic", "N/A"),
        mitre_url=mitre.get("url", ""),
        mitigation_steps=mitre.get("mitigation", []),
    )
