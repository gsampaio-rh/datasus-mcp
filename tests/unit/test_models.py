"""Unit tests for domain models, system registry, and validation functions."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from datasus_mcp.domain.models import (
    BRAZILIAN_STATES,
    SYSTEMS,
    DataCoverage,
    DataFile,
    SystemInfo,
    validate_state,
    validate_system,
    validate_year,
)


class TestSystemsRegistry:
    """Verify the SYSTEMS dict is complete and correct."""

    EXPECTED_SYSTEMS = {"SIM", "SINASC", "SIH", "SIA", "SINAN", "CNES", "SI-PNI", "SISAB"}

    def test_all_eight_systems_present(self):
        assert set(SYSTEMS.keys()) == self.EXPECTED_SYSTEMS

    def test_each_system_is_system_info(self):
        for name, info in SYSTEMS.items():
            assert isinstance(info, SystemInfo), f"{name} is not a SystemInfo"

    def test_each_system_has_name_matching_key(self):
        for key, info in SYSTEMS.items():
            assert info.name == key

    def test_each_system_has_nonempty_groups(self):
        for name, info in SYSTEMS.items():
            assert len(info.groups) > 0, f"{name} has no groups"

    def test_each_system_has_valid_coverage_range(self):
        for name, info in SYSTEMS.items():
            assert info.coverage_start <= info.coverage_end, (
                f"{name} coverage_start ({info.coverage_start}) > "
                f"coverage_end ({info.coverage_end})"
            )

    def test_each_system_has_descriptions(self):
        for name, info in SYSTEMS.items():
            assert info.full_name_pt, f"{name} missing full_name_pt"
            assert info.full_name_en, f"{name} missing full_name_en"
            assert info.description, f"{name} missing description"
            assert info.source_document, f"{name} missing source_document"

    def test_sim_specific_fields(self):
        sim = SYSTEMS["SIM"]
        assert sim.coverage_start == 1996
        assert "DO" in sim.groups

    def test_sinasc_specific_fields(self):
        sinasc = SYSTEMS["SINASC"]
        assert sinasc.coverage_start == 1996
        assert "DN" in sinasc.groups


class TestBrazilianStates:
    """Verify the BRAZILIAN_STATES dict is complete."""

    def test_has_27_states(self):
        assert len(BRAZILIAN_STATES) == 27

    def test_all_uf_codes_are_two_letters(self):
        for uf in BRAZILIAN_STATES:
            assert len(uf) == 2, f"UF '{uf}' is not 2 characters"
            assert uf.isalpha(), f"UF '{uf}' is not alphabetic"
            assert uf.isupper(), f"UF '{uf}' is not uppercase"

    def test_known_states_present(self):
        known = {"SP", "RJ", "MG", "BA", "RS", "PR", "PE", "CE", "AM", "DF"}
        for uf in known:
            assert uf in BRAZILIAN_STATES, f"Missing state: {uf}"

    def test_sao_paulo(self):
        assert BRAZILIAN_STATES["SP"] == "São Paulo"

    def test_rio_de_janeiro(self):
        assert BRAZILIAN_STATES["RJ"] == "Rio de Janeiro"


class TestDataFileModel:
    """Test the DataFile Pydantic model."""

    def test_valid_data_file(self):
        f = DataFile(
            system="SIM", group="DO", state="SP", year=2022, filename="DOSP2022.dbc"
        )
        assert f.system == "SIM"
        assert f.state == "SP"

    def test_system_normalized_to_uppercase(self):
        f = DataFile(
            system="sim", group="DO", state="SP", year=2022, filename="test.dbc"
        )
        assert f.system == "SIM"

    def test_invalid_state_rejected(self):
        with pytest.raises(ValidationError, match="Invalid state code"):
            DataFile(
                system="SIM", group="DO", state="XX", year=2022, filename="test.dbc"
            )

    def test_invalid_system_rejected(self):
        with pytest.raises(ValidationError, match="Invalid system"):
            DataFile(
                system="FAKE", group="DO", state="SP", year=2022, filename="test.dbc"
            )


class TestDataCoverageModel:
    """Test the DataCoverage Pydantic model."""

    def test_valid_coverage(self):
        c = DataCoverage(
            system="SIM",
            states=["SP", "RJ"],
            years=[2020, 2021, 2022],
            description="Mortality data",
        )
        assert c.system == "SIM"
        assert len(c.states) == 2
        assert len(c.years) == 3


class TestValidationFunctions:
    """Test the standalone validation functions."""

    def test_validate_system_valid(self):
        assert validate_system("SIM") == "SIM"
        assert validate_system("sim") == "SIM"
        assert validate_system("Sinasc") == "SINASC"

    def test_validate_system_invalid(self):
        with pytest.raises(ValueError, match="Unknown system"):
            validate_system("NOPE")

    def test_validate_state_valid(self):
        assert validate_state("SP") == "SP"
        assert validate_state("sp") == "SP"
        assert validate_state("Rj") == "RJ"

    def test_validate_state_invalid(self):
        with pytest.raises(ValueError, match="Unknown state"):
            validate_state("XX")

    def test_validate_year_within_range(self):
        assert validate_year(2020, "SIM") == 2020

    def test_validate_year_before_coverage(self):
        with pytest.raises(ValueError, match="outside .* coverage range"):
            validate_year(1990, "SIM")

    def test_validate_year_after_coverage(self):
        with pytest.raises(ValueError, match="outside .* coverage range"):
            validate_year(2099, "SIM")

    def test_validate_si_pni_with_hyphen(self):
        assert validate_system("SI-PNI") == "SI-PNI"
