"""Unit tests for ICD-10 and municipality dictionary lookups."""

from __future__ import annotations

from datasus_mcp.infrastructure.dictionaries import ICD10Dictionary, MunicipioDictionary


class TestICD10Lookup:
    def test_exact_code_returns_description(self):
        desc = ICD10Dictionary.lookup("I219")
        assert desc is not None
        assert "infarto" in desc.lower()

    def test_code_with_dot_format(self):
        desc = ICD10Dictionary.lookup("I21.9")
        assert desc is not None

    def test_case_insensitive_code(self):
        desc = ICD10Dictionary.lookup("i219")
        assert desc is not None

    def test_nonexistent_code_returns_none(self):
        assert ICD10Dictionary.lookup("ZZZ99") is None

    def test_dengue_code(self):
        desc = ICD10Dictionary.lookup("A90")
        assert desc is not None
        assert "dengue" in desc.lower()


class TestICD10Search:
    def test_search_by_term(self):
        results = ICD10Dictionary.search("dengue")
        assert len(results) > 0
        codes = [r["code"] for r in results]
        assert "A90" in codes

    def test_search_case_insensitive(self):
        upper = ICD10Dictionary.search("DENGUE")
        lower = ICD10Dictionary.search("dengue")
        assert len(upper) == len(lower)

    def test_search_with_limit(self):
        results = ICD10Dictionary.search("infarto", limit=3)
        assert len(results) <= 3

    def test_search_no_results(self):
        results = ICD10Dictionary.search("xyznonexistent")
        assert results == []


class TestICD10Chapter:
    def test_chapter_for_cardiovascular(self):
        chapter = ICD10Dictionary.get_chapter("I219")
        assert chapter is not None
        # Chapter IX is circulatory system diseases
        assert "circulat" in chapter.lower() or "aparelho" in chapter.lower()

    def test_chapter_for_infectious(self):
        chapter = ICD10Dictionary.get_chapter("A90")
        assert chapter is not None
        assert "infecciosas" in chapter.lower() or "parasit" in chapter.lower()

    def test_get_chapters_returns_list(self):
        chapters = ICD10Dictionary.get_chapters()
        assert len(chapters) >= 20
        assert all("chapter" in ch for ch in chapters)
        assert all("description" in ch for ch in chapters)


class TestMunicipioLookup:
    def test_lookup_sao_paulo(self):
        info = MunicipioDictionary.lookup("3550308")
        assert info is not None
        assert info["name"] == "São Paulo"

    def test_lookup_nonexistent_returns_none(self):
        assert MunicipioDictionary.lookup("0000000") is None


class TestMunicipioSearch:
    def test_search_by_name(self):
        results = MunicipioDictionary.search("São Paulo")
        assert len(results) > 0
        codes = [r["code"] for r in results]
        assert "3550308" in codes

    def test_search_case_insensitive(self):
        results = MunicipioDictionary.search("são paulo")
        assert len(results) > 0

    def test_search_with_state_filter(self):
        results = MunicipioDictionary.search("São Paulo", state="35")
        assert len(results) > 0
        assert all(r["uf_code"] == "35" for r in results)

    def test_search_with_limit(self):
        results = MunicipioDictionary.search("São", limit=5)
        assert len(results) <= 5

    def test_search_no_results(self):
        results = MunicipioDictionary.search("xyznonexistent")
        assert results == []
