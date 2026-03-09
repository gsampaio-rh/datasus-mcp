"""Prompt templates for guided DATASUS data analysis workflows."""

from __future__ import annotations


def mortality_investigation(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a mortality investigation using SIM data."""
    return (
        f"Investigate mortality patterns in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `query_mortality` to get the top causes of death\n"
        "2. Use `lookup_icd10` to understand any unfamiliar ICD-10 codes\n"
        "3. Compare male vs female mortality using the `sex` filter\n"
        "4. Check specific ICD-10 chapters (e.g. cardiovascular 'I', "
        "neoplasms 'C', external causes 'V'-'Y')\n"
        "5. Use `lookup_municipality` to decode any municipality codes\n"
        "6. Present a summary with top causes, sex differences, "
        "and notable patterns\n\n"
        "Key context:\n"
        "- Cardiovascular diseases (Chapter IX, codes I00-I99) are "
        "typically the leading cause of death in Brazil\n"
        "- External causes (Chapter XX, codes V01-Y98) are significant "
        "for younger populations\n"
        "- Always note the total death count for the period"
    )


def maternal_health_analysis(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a maternal and neonatal health analysis."""
    return (
        f"Analyze maternal and neonatal health in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `query_births` to get overall birth statistics\n"
        "2. Compare cesarean vs vaginal delivery rates\n"
        "3. Use `query_mortality` with ICD-10 prefix 'O' "
        "(pregnancy/childbirth complications) for maternal deaths\n"
        "4. Use `query_mortality` with ICD-10 prefix 'P' "
        "(perinatal conditions) for neonatal deaths\n"
        "5. Cross-reference with `lookup_municipality` for geographic "
        "patterns\n"
        "6. Present findings on cesarean rates, maternal mortality ratio, "
        "and neonatal outcomes\n\n"
        "Key context:\n"
        "- Brazil's cesarean rate (~57%) is among the highest globally\n"
        "- WHO recommends cesarean rates between 10-15%\n"
        "- Maternal mortality ratio (MMR) target: <70 per 100K live births\n"
        "- ICD-10 Chapter XV (O00-O99): pregnancy/childbirth complications"
    )


def hospital_utilization_analysis(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a hospital utilization and cost analysis using SIH data."""
    return (
        f"Analyze hospital utilization and costs in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `query_hospitalizations` to get top admission diagnoses\n"
        "2. Note total admissions, average length of stay, and costs\n"
        "3. Filter by specific diagnoses using the `diagnosis_icd10` param "
        "(e.g. 'I' for cardiovascular, 'J' for respiratory)\n"
        "4. Compare male vs female hospitalization patterns\n"
        "5. Use `search_facilities` to understand hospital capacity "
        "in the region\n"
        "6. Present findings on utilization patterns, high-cost diagnoses, "
        "and capacity\n\n"
        "Key context:\n"
        "- SIH covers only SUS-funded admissions (~75% of all admissions)\n"
        "- Average length of stay in Brazil is ~5-6 days\n"
        "- High-cost diagnoses often include cardiovascular procedures, "
        "cancer treatment, and trauma\n"
        "- VAL_TOT is in Brazilian Reais (BRL)"
    )


def facility_assessment(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a health facility infrastructure assessment using CNES."""
    return (
        f"Assess health facility infrastructure in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `search_facilities` to get facility distribution by type\n"
        "2. Filter for hospitals using `facility_type='Hospital'`\n"
        "3. Check primary care coverage with `facility_type='Centro de "
        "Saúde'` or `facility_type='Posto'`\n"
        "4. Use `lookup_municipality` to understand geographic distribution\n"
        "5. Cross-reference with population data for per-capita metrics\n"
        "6. Present findings on facility availability, primary care "
        "coverage, and hospital capacity\n\n"
        "Key context:\n"
        "- CNES includes both public and private facilities\n"
        "- Brazil's health system relies on primary care (UBS) as the "
        "entry point\n"
        "- Facility types include Hospitals, UBS, UPA, CAPS, SAMU, etc.\n"
        "- VINC_SUS=1 indicates the facility serves SUS patients"
    )


def disease_surveillance(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a disease surveillance analysis using SINAN data."""
    return (
        f"Analyze notifiable disease surveillance in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `query_diseases` with disease='DENG' to check dengue cases\n"
        "2. Compare confirmation rates across classifications\n"
        "3. Check outcomes (cure, death) from the evolution summary\n"
        "4. Use `query_diseases` for other arboviruses (CHIK, ZIKA)\n"
        "5. Use `lookup_municipality` for geographic patterns\n"
        "6. Use `compare_indicators` to contrast with mortality data\n"
        "7. Present findings on case volume, confirmation rates, "
        "lethality, and geographic spread\n\n"
        "Key context:\n"
        "- SINAN covers mandatory-notification diseases\n"
        "- Available diseases: DENG (Dengue), CHIK (Chikungunya), "
        "ZIKA (Zika), MALA (Malaria), TUBE (Tuberculosis), "
        "HANS (Leprosy), ANIM (Venomous Animals)\n"
        "- CLASSI_FIN=1 means confirmed case\n"
        "- EVOLUCAO=1 means cure, 2 means death by the notified disease\n"
        "- Brazil has periodic dengue epidemics with seasonal patterns"
    )


def vaccination_coverage(
    region: str = "Brasil",
    period: str = "último ano",
) -> str:
    """Guide a vaccination coverage analysis using SI-PNI data."""
    return (
        f"Analyze vaccination coverage in {region} "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `query_vaccinations` to get overall doses administered\n"
        "2. Filter by specific vaccines to check coverage\n"
        "3. Compare male vs female vaccination using the `sex` filter\n"
        "4. Use `compare_indicators` for multi-state comparison\n"
        "5. Present findings on most-administered vaccines, coverage "
        "gaps, and demographic patterns\n\n"
        "Key context:\n"
        "- SI-PNI records individual vaccination events\n"
        "- Brazil's National Immunization Program (PNI) is one of the "
        "largest in the world\n"
        "- Key vaccines: BCG, Hepatitis B, Polio, DTP, MMR, COVID-19\n"
        "- Coverage targets vary by vaccine (generally 90-95%)\n"
        "- Data may include dose type (1st, 2nd, booster)"
    )


def regional_comparison(
    indicator: str = "mortality",
    period: str = "último ano",
) -> str:
    """Guide a multi-state health indicator comparison."""
    return (
        f"Compare {indicator} across Brazilian states "
        f"for the period: {period}.\n\n"
        "Steps:\n"
        "1. Use `compare_indicators` with 2+ states to get a comparison "
        "table\n"
        "2. Identify states with highest and lowest values\n"
        "3. Use individual query tools to drill into outlier states\n"
        "4. Use `lookup_municipality` for within-state analysis\n"
        "5. Present findings with regional context (North, Northeast, "
        "Southeast, South, Central-West)\n\n"
        "Key context:\n"
        "- Valid indicators: mortality, births, hospitalizations\n"
        "- Brazil has 27 states (26 states + Distrito Federal)\n"
        "- Large regional health disparities exist (North/Northeast "
        "vs Southeast/South)\n"
        "- Population-adjusted rates are more meaningful than raw counts\n"
        "- Compare with national averages for context"
    )
