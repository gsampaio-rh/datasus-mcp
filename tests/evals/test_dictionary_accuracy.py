"""Dictionary accuracy evals.

Verify that ICD-10 and municipality dictionaries contain correct,
well-known reference data.
"""

from __future__ import annotations

import pytest

from datasus_mcp.infrastructure.dictionaries import ICD10Dictionary, MunicipioDictionary


class TestICD10Accuracy:
    @pytest.mark.eval
    def test_i219_maps_to_infarto(self):
        desc = ICD10Dictionary.lookup("I219")
        assert desc is not None
        assert "infarto" in desc.lower()

    @pytest.mark.eval
    def test_a90_maps_to_dengue(self):
        desc = ICD10Dictionary.lookup("A90")
        assert desc is not None
        assert "dengue" in desc.lower()

    @pytest.mark.eval
    def test_j189_maps_to_pneumonia(self):
        desc = ICD10Dictionary.lookup("J189")
        assert desc is not None
        assert "pneumonia" in desc.lower()

    @pytest.mark.eval
    def test_c349_maps_to_lung_cancer(self):
        desc = ICD10Dictionary.lookup("C349")
        assert desc is not None
        # Portuguese: brônquio or pulmão
        assert "brônquio" in desc.lower() or "pulmão" in desc.lower() or "bronqu" in desc.lower()

    @pytest.mark.eval
    def test_search_dengue_finds_a90(self):
        results = ICD10Dictionary.search("dengue")
        codes = [r["code"] for r in results]
        assert "A90" in codes

    @pytest.mark.eval
    def test_search_infarto_finds_i21_codes(self):
        results = ICD10Dictionary.search("infarto")
        codes = [r["code"] for r in results]
        assert any(c.startswith("I21") for c in codes)

    @pytest.mark.eval
    def test_has_at_least_10000_entries(self):
        ICD10Dictionary._load()
        assert ICD10Dictionary._subcategorias is not None
        assert len(ICD10Dictionary._subcategorias) >= 10000

    @pytest.mark.eval
    def test_chapters_cover_all_major_areas(self):
        chapters = ICD10Dictionary.get_chapters()
        descriptions = [ch["description"].lower() for ch in chapters]
        desc_text = " ".join(descriptions)

        assert "infecciosas" in desc_text
        assert "neoplasias" in desc_text or "tumores" in desc_text
        assert "circulat" in desc_text
        assert "respirat" in desc_text
        assert "causas externas" in desc_text


class TestMunicipioAccuracy:
    @pytest.mark.eval
    def test_sao_paulo_code(self):
        info = MunicipioDictionary.lookup("3550308")
        assert info is not None
        assert info["name"] == "São Paulo"
        assert info["uf_code"] == "35"

    @pytest.mark.eval
    def test_rio_de_janeiro_code(self):
        info = MunicipioDictionary.lookup("3304557")
        assert info is not None
        assert info["name"] == "Rio de Janeiro"
        assert info["uf_code"] == "33"

    @pytest.mark.eval
    def test_brasilia_code(self):
        info = MunicipioDictionary.lookup("5300108")
        assert info is not None
        assert "Brasília" in info["name"]

    @pytest.mark.eval
    def test_has_at_least_5500_municipalities(self):
        MunicipioDictionary._load()
        assert MunicipioDictionary._municipios is not None
        assert len(MunicipioDictionary._municipios) >= 5500

    @pytest.mark.eval
    def test_state_capitals_findable(self):
        """All 27 state capitals should be searchable by name."""
        capitals = [
            "Rio Branco", "Maceió", "Manaus", "Macapá", "Salvador",
            "Fortaleza", "Brasília", "Vitória", "Goiânia", "São Luís",
            "Belo Horizonte", "Campo Grande", "Cuiabá", "Belém",
            "João Pessoa", "Recife", "Teresina", "Curitiba",
            "Rio de Janeiro", "Natal", "Porto Velho", "Boa Vista",
            "Porto Alegre", "Florianópolis", "Aracaju", "São Paulo",
            "Palmas",
        ]
        for capital in capitals:
            results = MunicipioDictionary.search(capital)
            assert len(results) > 0, f"Capital '{capital}' not found"
