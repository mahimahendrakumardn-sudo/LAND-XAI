from typing import Dict, Any, Optional

class SmsTemplateEngine:
    """
    Renders standard, concise SMS alerts formatted for multi-temporal land monitoring events.
    """

    @staticmethod
    def render(alert_type: str, data: Dict[str, Any]) -> str:
        location = data.get("location_name", "Karnataka Study Area")
        start_date = data.get("observation_start", "2022")
        end_date = data.get("observation_end", "2026")
        from_class = data.get("previous_class", "Agriculture")
        to_class = data.get("current_class", "Built-up")
        confidence = int(float(data.get("confidence", 0.85)) * 100)

        alert_type_upper = alert_type.upper()

        if alert_type_upper == "WATER_BODY_REDUCTION":
            return (
                f"🚨 LAND-XAI ALERT: Persistent water-body reduction detected near {location}. "
                f"Observation period: {start_date} - {end_date}. "
                f"Please review the LAND-XAI GIS dashboard."
            )
        elif alert_type_upper == "VEGETATION_LOSS":
            return (
                f"🚨 LAND-XAI ALERT: Persistent vegetation loss detected near {location}. "
                f"Observation period: {start_date} - {end_date}. "
                f"Please review the LAND-XAI GIS dashboard."
            )
        elif alert_type_upper == "AGRICULTURE_CONVERSION":
            return (
                f"🚨 LAND-XAI ALERT: Significant agricultural land transformation detected near {location}. "
                f"Observed transition: {from_class} -> {to_class}. "
                f"Please review the LAND-XAI GIS dashboard."
            )
        elif alert_type_upper == "URBAN_EXPANSION":
            return (
                f"🚨 LAND-XAI ALERT: Significant built-up expansion detected near {location}. "
                f"Please review the LAND-XAI GIS dashboard."
            )
        elif alert_type_upper == "HIGH_TRANSFORMATION_RISK":
            return (
                f"🚨 LAND-XAI ALERT: High land transformation risk ({confidence}%) projected near {location}. "
                f"Please review the LAND-XAI GIS dashboard."
            )
        else:
            return (
                f"🚨 LAND-XAI ALERT: Persistent land transformation detected near {location}. "
                f"Confidence: {confidence}%. "
                f"Please review the LAND-XAI GIS dashboard."
            )
