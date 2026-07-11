"""
PCAP upload and analysis endpoint.
"""

from datetime import datetime

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.database import get_db
from backend.app.services.alert_service import create_alert
from backend.app.services.insight_service import generate_insight
from backend.app.services.pcap_service import parse_pcap
from backend.app.services.prediction_service import prediction_service

router = APIRouter(prefix="/api", tags=["Upload"])


@router.post("/upload-pcap")
async def upload_pcap(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a PCAP file for batch analysis."""
    if not file.filename.endswith((".pcap", ".pcapng", ".cap")):
        raise HTTPException(400, "File must be a .pcap, .pcapng, or .cap file")

    content = await file.read()
    if len(content) > 50 * 1024 * 1024:  # 50MB limit
        raise HTTPException(400, "File too large. Maximum 50MB.")

    if not prediction_service.is_loaded:
        raise HTTPException(503, "ML model not loaded.")

    packets = parse_pcap(content)
    if not packets:
        raise HTTPException(400, "No valid packets found in file")

    results = []
    alerts_created = 0

    for pkt in packets:
        try:
            pred = prediction_service.predict(pkt["features"])
            pred["source_ip"] = pkt.get("source_ip")
            pred["dest_ip"] = pkt.get("dest_ip")
            pred["protocol"] = pkt.get("protocol")

            if pred["prediction"] == "Attack":
                await create_alert(
                    db=db,
                    attack_type=pred["attack_type"],
                    attack_category=pred["attack_category"],
                    severity=pred["severity"],
                    confidence=pred["confidence"],
                    source_ip=pkt.get("source_ip"),
                    dest_ip=pkt.get("dest_ip"),
                    protocol=pkt.get("protocol"),
                )
                alerts_created += 1

            results.append(pred)
        except Exception:
            continue

    attack_count = sum(1 for r in results if r["prediction"] == "Attack")

    return {
        "filename": file.filename,
        "total_packets": len(packets),
        "analyzed": len(results),
        "attacks_detected": attack_count,
        "normal_traffic": len(results) - attack_count,
        "alerts_created": alerts_created,
        "results": results[:100],  # Return first 100 results
        "timestamp": datetime.utcnow().isoformat(),
    }
