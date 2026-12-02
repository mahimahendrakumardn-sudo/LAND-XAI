import logging
import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# IPCC Tier-1 AFOLU Defaults for Tropical Dry/Moist Peninsula India (Karnataka)
# Biomass densities in metric tons of dry matter per hectare (t DM/ha)
BIOMASS_DENSITY = {
    "Tree/Forest": 125.0,        # Tropical dry deciduous / moist forest canopy
    "Cropland": 12.0,            # Annual crop biomass seasonal average
    "Grassland": 8.5,            # Scrubland and semi-arid savanna
    "Water": 0.0,                # Open water bodies / wetlands
    "Built-up": 2.0,             # Urban infrastructure with minimal vegetation
    "Bare/Sparse land": 1.0      # Excavated soil / barren rock
}

# Carbon fraction of dry biomass (IPCC 2006 / 2019 Refinement)
CARBON_FRACTION = 0.47

# Ratio of molecular weights: 44 (CO2) / 12 (C)
CO2_TO_C_RATIO = 44.0 / 12.0  # ~3.6667

# Topsoil Soil Organic Carbon (SOC) stock in top 30cm (t C/ha)
SOC_REFERENCE = {
    "Tree/Forest": 65.0,
    "Cropland": 38.0,
    "Grassland": 32.0,
    "Water": 15.0,
    "Built-up": 10.0,
    "Bare/Sparse land": 12.0
}

class CarbonStockEngine:
    """
    SDG 13 Climate Action Module.
    Calculates Above-Ground Biomass (AGB), Carbon Stock fluxes (t C),
    and equivalent greenhouse gas emissions (t CO2e) caused by multi-temporal
    land transformations and urban encroachment across Karnataka.
    """

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(CarbonStockEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        logger.info("Initialized CarbonStockEngine for SDG 13 Climate Action.")

    def calculate_transition_carbon_loss(
        self,
        from_class: str,
        to_class: str,
        area_hectares: float,
        years: float = 3.0
    ) -> Dict[str, Any]:
        """
        Calculates loss of Above-Ground Biomass, Carbon Stock, and CO2 equivalent
        when land transitions from one class to another.
        """
        initial_agb = BIOMASS_DENSITY.get(from_class, 10.0)
        final_agb = BIOMASS_DENSITY.get(to_class, 2.0)
        delta_agb_per_ha = max(0.0, initial_agb - final_agb)
        total_agb_lost = delta_agb_per_ha * area_hectares

        # Biomass Carbon Loss
        biomass_c_lost = total_agb_lost * CARBON_FRACTION

        # Soil Organic Carbon (SOC) loss factor
        initial_soc = SOC_REFERENCE.get(from_class, 30.0)
        final_soc = SOC_REFERENCE.get(to_class, 10.0)
        delta_soc_per_ha = max(0.0, initial_soc - final_soc)
        total_soc_lost = delta_soc_per_ha * area_hectares * 0.40  # 40% released over transition horizon

        total_c_loss = biomass_c_lost + total_soc_lost
        total_co2e_emissions = total_c_loss * CO2_TO_C_RATIO

        # Annualized rate
        annual_co2e = total_co2e_emissions / max(1.0, years)

        return {
            "from_class": from_class,
            "to_class": to_class,
            "area_hectares": area_hectares,
            "years": years,
            "initial_biomass_t_dm_per_ha": initial_agb,
            "final_biomass_t_dm_per_ha": final_agb,
            "biomass_lost_tons": round(total_agb_lost, 2),
            "carbon_stock_lost_tC": round(total_c_loss, 2),
            "co2e_emissions_tons": round(total_co2e_emissions, 2),
            "annual_emissions_rate_tCO2e_yr": round(annual_co2e, 2),
            "methodology": "IPCC Tier-1 AFOLU Allometric Carbon Accounting"
        }

    def get_pilot_stations_carbon_impact(self) -> List[Dict[str, Any]]:
        """
        Calculates projected 3-year carbon stock loss and CO2 emissions
        for all pilot stations in Bengaluru Urban based on predicted transition risk.
        """
        stations_data = [
            {"station_id": "STN-BLR-001", "name": "Bellandur Wetland Buffer", "area_ha": 45.0, "current": "Tree/Forest", "target": "Built-up", "risk_prob": 0.942},
            {"station_id": "STN-BLR-002", "name": "Devanahalli Airport Corridor", "area_ha": 120.0, "current": "Cropland", "target": "Built-up", "risk_prob": 0.915},
            {"station_id": "STN-BLR-003", "name": "Whitefield IT Corridor", "area_ha": 65.0, "current": "Grassland", "target": "Built-up", "risk_prob": 0.887},
            {"station_id": "STN-BLR-004", "name": "Peenya Industrial Buffer", "area_ha": 35.0, "current": "Cropland", "target": "Built-up", "risk_prob": 0.780},
            {"station_id": "STN-BLR-005", "name": "Sarjapur Tech Growth Corridor", "area_ha": 85.0, "current": "Cropland", "target": "Built-up", "risk_prob": 0.845},
            {"station_id": "STN-BLR-006", "name": "Yelahanka North Sector", "area_ha": 40.0, "current": "Tree/Forest", "target": "Built-up", "risk_prob": 0.720},
            {"station_id": "STN-BLR-007", "name": "Electronic City Phase 2", "area_ha": 50.0, "current": "Grassland", "target": "Built-up", "risk_prob": 0.650},
            {"station_id": "STN-BLR-008", "name": "Kengeri Western Sector", "area_ha": 55.0, "current": "Cropland", "target": "Built-up", "risk_prob": 0.580}
        ]

        results = []
        for s in stations_data:
            expected_converted_area = s["area_ha"] * s["risk_prob"]
            impact = self.calculate_transition_carbon_loss(
                from_class=s["current"],
                to_class=s["target"],
                area_hectares=expected_converted_area,
                years=3.0
            )
            results.append({
                "station_id": s["station_id"],
                "station_name": s["name"],
                "total_area_ha": s["area_ha"],
                "at_risk_area_ha": round(expected_converted_area, 2),
                "risk_probability": s["risk_prob"],
                "initial_class": s["current"],
                "projected_class": s["target"],
                "carbon_stock_lost_tC": impact["carbon_stock_lost_tC"],
                "co2e_emissions_tons": impact["co2e_emissions_tons"],
                "annual_tCO2e": impact["annual_emissions_rate_tCO2e_yr"]
            })

        return results

    def get_summary(self) -> Dict[str, Any]:
        """Returns aggregate carbon stock monitoring telemetry across all pilot zones."""
        stations = self.get_pilot_stations_carbon_impact()
        total_co2e = sum(s["co2e_emissions_tons"] for s in stations)
        total_c_loss = sum(s["carbon_stock_lost_tC"] for s in stations)
        total_at_risk_ha = sum(s["at_risk_area_ha"] for s in stations)

        return {
            "sdg_target": "SDG 13.2 (Integrate climate change measures into national policies and planning)",
            "operational_status": "OPERATIONAL_ESTIMATOR_ACTIVE",
            "pilot_stations_evaluated": len(stations),
            "total_at_risk_area_ha": round(total_at_risk_ha, 2),
            "projected_3yr_carbon_stock_loss_tC": round(total_c_loss, 2),
            "projected_3yr_co2e_emissions_tons": round(total_co2e, 2),
            "annualized_co2e_emissions_tons": round(total_co2e / 3.0, 2),
            "high_carbon_vulnerability_station": "Bellandur Wetland Buffer (Tree/Canopy Encroachment)",
            "ipcc_tier_level": "IPCC Tier-1 AFOLU Allometric Carbon Stock Flux Model",
            "last_calculated": datetime.datetime.utcnow().isoformat() + "Z"
        }
