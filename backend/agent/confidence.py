"""
Confidence Scorer — Evaluates how trustworthy the agent's data is
based on the number of data points, source diversity, and data freshness.
"""

from datetime import date

def score_confidence(tool_results: dict) -> dict:
    """
    Takes a dict of tool_name -> result and produces an overall 
    confidence score (0-100) with per-source breakdowns.
    """
    scores = {}
    weights = {}

    # DB1 Transaction Data — high weight, these are real government records
    if "db_get_project_info" in tool_results:
        data = tool_results["db_get_project_info"]
        if "error" not in data:
            txn_count = data.get("total_txns", 0)
            # More transactions = higher confidence
            if txn_count >= 15:
                scores["DB1_transactions"] = 95
            elif txn_count >= 5:
                scores["DB1_transactions"] = 75
            elif txn_count >= 1:
                scores["DB1_transactions"] = 50
            else:
                scores["DB1_transactions"] = 10
            weights["DB1_transactions"] = 0.35
        else:
            scores["DB1_transactions"] = 0
            weights["DB1_transactions"] = 0.35

    # DB2 RERA Data
    if "db_project_rera_info" in tool_results:
        data = tool_results["db_project_rera_info"]
        if "error" not in data:
            scores["DB2_rera"] = 90 if data.get("approval_status") == "Approved" else 50
        else:
            scores["DB2_rera"] = 0
        weights["DB2_rera"] = 0.15

    # DB3 Listing Data
    if "db_listing_prices" in tool_results:
        data = tool_results["db_listing_prices"]
        if "error" not in data:
            count = data.get("total_listings", 0)
            scores["DB3_listings"] = min(count * 20, 90)
        else:
            scores["DB3_listings"] = 0
        weights["DB3_listings"] = 0.20

    # DB4 Amenities
    if "db_nearby_amenities" in tool_results or "db_location_score" in tool_results:
        scores["DB4_amenities"] = 85
        weights["DB4_amenities"] = 0.10

    # Web Search
    if "web_search_listing" in tool_results or "web_search_trends" in tool_results:
        scores["web_search"] = 60  # Lower confidence — LLM-generated estimates
        weights["web_search"] = 0.10

    # Calculators — deterministic, always accurate
    calc_tools = ["db_stamp_duty_calc", "db_rental_yield", "db_location_score"]
    if any(t in tool_results for t in calc_tools):
        scores["calculators"] = 100
        weights["calculators"] = 0.10

    # Calculate weighted average
    if not weights:
        return {"overall_confidence": 0, "grade": "F", "breakdown": {}, "recommendation": "Insufficient data"}

    total_weight = sum(weights.values())
    weighted_sum = sum(scores.get(k, 0) * weights.get(k, 0) for k in weights)
    overall = round(weighted_sum / total_weight, 1) if total_weight > 0 else 0

    # Letter grade
    if overall >= 85:
        grade = "A"
        rec = "High confidence — data from multiple verified sources"
    elif overall >= 70:
        grade = "B"
        rec = "Good confidence — some data gaps but core metrics are reliable"
    elif overall >= 50:
        grade = "C"
        rec = "Moderate confidence — verify numbers with additional research"
    else:
        grade = "D"
        rec = "Low confidence — insufficient data, use with caution"

    return {
        "overall_confidence": overall,
        "grade": grade,
        "recommendation": rec,
        "breakdown": scores
    }
