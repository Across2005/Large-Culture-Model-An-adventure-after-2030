import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "bibliography_expansion.py"
SPEC = importlib.util.spec_from_file_location("bibliography_expansion", SCRIPT)
bib = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bib)


def row(**overrides):
    base = {
        "candidate_id": "L0001",
        "clusters": "A_mechanism_representation",
        "queries": "mechanism interpretability representation engineering language models",
        "title": "A Test Paper",
        "authors": "Ada Lovelace；Alan Turing",
        "year": "2024",
        "venue": "Test Conference",
        "doi": "10.1234/example",
        "arxiv_id": "",
        "url": "https://openalex.org/W123",
        "type": "conference-paper",
        "score": "0.5",
        "duplicate_count": "1",
        "verification_status": "元数据级",
    }
    base.update(overrides)
    return base


class CandidateParsingTests(unittest.TestCase):
    def test_tsv_parser_preserves_embedded_newline(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "candidates.tsv"
            path.write_text('candidate_id\ttitle\tabstract\nL1\tOne\t"line one\nline two"\nL2\tTwo\tplain\n', encoding="utf-8")
            rows = bib.read_tsv(path)
        self.assertEqual([r["candidate_id"] for r in rows], ["L1", "L2"])
        self.assertEqual(rows[0]["abstract"], "line one\nline two")

    def test_doi_and_arxiv_normalization(self):
        self.assertEqual(bib.normalize_doi("https://doi.org/10.1234/ABC"), "10.1234/abc")
        self.assertEqual(bib.normalize_doi("doi:10.48550/arxiv.2309.15217"), "10.48550/arxiv.2309.15217")
        self.assertEqual(bib.extract_arxiv("10.48550/arxiv.2309.15217"), "2309.15217")
        self.assertEqual(bib.extract_arxiv("http://arxiv.org/abs/physics/0004057v1"), "physics/0004057")
        self.assertEqual(bib.extract_arxiv("https://arxiv.org/abs/2310.06824v3"), "2310.06824")

    def test_exact_existing_overlap_is_excluded(self):
        rows = [
            row(candidate_id="L0276", title="Could a Large Language Model be Conscious?", year="2023"),
            row(candidate_id="L9999", title="A New Paper", year="2024"),
        ]
        decisions = bib.decide_rows(rows, {"L0276", "L0106", "L0083", "L0084"})
        self.assertEqual([r["decision"] for r in decisions], ["exclude", "include"])
        self.assertEqual(decisions[0]["exclusion_reason"], "existing_readme")

    def test_same_title_versions_are_retained_and_linked(self):
        rows = [
            row(candidate_id="L0675", title="RAGAs: Automated Evaluation of Retrieval Augmented Generation", year="2024", type="conference-paper"),
            row(candidate_id="L0677", title="Ragas: Automated Evaluation of Retrieval Augmented Generation", year="2023", type="preprint"),
        ]
        decided = bib.decide_rows(rows, set())
        self.assertEqual(len(decided), 2)
        self.assertEqual(decided[0]["version_group"], decided[1]["version_group"])
        self.assertNotEqual(decided[0]["version_group"], "")


class ClassificationTests(unittest.TestCase):
    def test_cluster_and_query_routing(self):
        cases = [
            (row(clusters="A_mechanism_representation"), "机器学习与人工智能"),
            (row(clusters="B_language_semiotics"), "语言学与符号学"),
            (row(clusters="C_cognition_consciousness"), "哲学·心灵认知与科学哲学"),
            (row(clusters="D_technology_labor", queries="responsible innovation artificial intelligence"), "AI 治理与负责任创新"),
            (row(clusters="D_technology_labor", queries="philosophy of technology objectification Marx"), "哲学·技术哲学与STS"),
            (row(clusters="D_technology_labor", queries="automation labor process theory"), "马克思主义与政治经济学"),
            (row(clusters="E_media_culture"), "文化研究与传媒"),
            (row(clusters="F_complex_inference", queries="retrieval augmented generation evaluation"), "推理系统与工程"),
            (row(clusters="F_complex_inference", queries="complexity science cognition"), "复杂系统与多智能体"),
            (row(clusters="F_complex_inference", queries="AI ecosystems socio-technical systems"), "AI 治理与负责任创新"),
            (row(candidate_id="L0013", clusters="A_mechanism_representation；F_complex_inference"), "推理系统与工程"),
            (row(candidate_id="L0205", clusters="B_language_semiotics；C_cognition_consciousness"), "哲学·心灵认知与科学哲学"),
        ]
        for source, expected in cases:
            with self.subTest(source=source["clusters"], query=source["queries"]):
                self.assertEqual(bib.classify(source), expected)


class RenderingTests(unittest.TestCase):
    def test_apa_conference_author_format(self):
        source = row(authors="Ada Lovelace；Alan Turing", title="A Test Paper", venue="Test Conference", doi="10.1234/example")
        rendered = bib.render_apa(source)
        self.assertEqual(rendered, "Lovelace, A., & Turing, A. (2024). *A Test Paper*. *Test Conference*. https://doi.org/10.1234/example")

    def test_gbt_conference_type_and_author_limit(self):
        source = row(authors="Ada Lovelace；Alan Turing；Grace Hopper；John von Neumann", type="conference-paper", doi="10.1234/example")
        rendered = bib.render_gbt(source)
        self.assertEqual(rendered, "LOVELACE A, TURING A, HOPPER G, 等. A Test Paper[C]. Test Conference, 2024. https://doi.org/10.1234/example.")

    def test_preprint_prefers_arxiv_over_openalex_url(self):
        source = row(type="preprint", venue="arXiv", doi="10.48550/arxiv.2309.15217", url="https://openalex.org/W123")
        self.assertIn("arXiv preprint. https://arxiv.org/abs/2309.15217", bib.render_apa(source))
        self.assertIn("[EB/OL]. 2024. https://arxiv.org/abs/2309.15217.", bib.render_gbt(source))

    def test_arxiv_venue_without_arxiv_id_is_not_claimed(self):
        source = row(type="preprint", venue="arXiv", doi="10.13140/RG.2.2.24791.80807", url="https://openalex.org/W123")
        self.assertNotIn("*arXiv*", bib.render_apa(source))
        self.assertNotIn("arXiv,", bib.render_gbt(source))
        self.assertIn("Preprint.", bib.render_apa(source))

    def test_venue_period_does_not_create_double_period(self):
        source = row(type="article", venue="Test Journal.", doi="10.1234/example")
        self.assertNotIn(".*.", bib.render_apa(source))
        self.assertNotIn(".,", bib.render_gbt(source))

    def test_title_period_does_not_create_double_period(self):
        source = row(title="A Test Paper.", type="preprint", venue="Zenodo", doi="10.5281/zenodo.123")
        self.assertNotIn(".*.", bib.render_apa(source))

    def test_aya_author_override_includes_middle_name(self):
        self.assertEqual(bib.apa_authors("Zheng Yong"), "Yong, Z.-X.")
        self.assertEqual(bib.gbt_authors("Zheng Yong"), "YONG Z-X")

    def test_non_arxiv_preprint_uses_neutral_label_and_venue(self):
        source = row(type="preprint", venue="Zenodo", doi="10.5281/zenodo.18717272", url="https://openalex.org/W123")
        self.assertIn("Preprint. *Zenodo*.", bib.render_apa(source))
        self.assertNotIn("arXiv preprint", bib.render_apa(source))
        self.assertIn("[EB/OL]. Zenodo, 2024.", bib.render_gbt(source))

    def test_template_affiliation_suffix_is_removed_from_title(self):
        source = row(candidate_id="L0643", title="Bridging Theory and Biology: A Critical Review Author: [Your Full Name] Affiliation: Independent Student Researcher")
        self.assertEqual(bib.clean_title(source), "Bridging Theory and Biology: A Critical Review")

    def test_ambiguous_chinese_names_use_explicit_overrides(self):
        cases = {
            "Chen Bo": "Chen, B.",
            "Qian Yang": "Qian, Y.",
            "Yao Xie": "Yao, X.",
            "Jing Ma": "Jing, M.",
            "Feng Bao": "Feng, B.",
            "Chen Yutao": "Chen, Y.",
            "Tan Zhi‐Xuan": "Tan, Z.-X.",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(bib.apa_authors(raw), expected)

    def test_chinese_surname_first_name_is_parsed(self):
        source = row(authors="Chen Yutao", year="2026", type="article", venue="Test Journal", doi="10.1234/example")
        self.assertTrue(bib.render_apa(source).startswith("Chen, Y. (2026)."))
        self.assertTrue(bib.render_gbt(source).startswith("CHEN Y."))

    def test_cjk_names_are_romanized_for_english_apa(self):
        cases = {
            "汉青 丁": "Ding, H.",
            "曼琦 张": "Zhang, M.",
            "刘海波": "Liu, H.",
            "刘海涛": "Liu, H.",
            "杨世宇": "Yang, S.",
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(bib.apa_authors(raw), expected)

    def test_cjk_spaced_names_are_romanized(self):
        source = row(authors="汉青 丁；曼琦 张", year="2024", type="article", venue="Test Journal", doi="10.1234/example")
        self.assertTrue(bib.render_apa(source).startswith("Ding, H., & Zhang, M. (2024)."))
        self.assertTrue(bib.render_gbt(source).startswith("DING H, ZHANG M."))

    def test_bigscience_group_author_is_not_split_into_people(self):
        raw = "Workshop, BigScience；:；Ada Lovelace；Alan Turing"
        self.assertEqual(bib.apa_authors(raw), "BigScience Workshop et al.")
        self.assertEqual(bib.gbt_authors(raw), "BIGSCIENCE WORKSHOP, 等")

    def test_lowercase_and_allcaps_surnames_are_normalized(self):
        self.assertTrue(bib.render_apa(row(authors="saeed shahrokhi")).startswith("Shahrokhi, S."))
        self.assertTrue(bib.render_apa(row(authors="IGOR I. GALYNKER")).startswith("Galynker, I. I."))

    def test_anonymous_label_is_not_parsed_as_person(self):
        source = row(authors="Anonymous for blind review", year="2026", type="dataset", venue="Zenodo", doi="10.5281/zenodo.19582021")
        self.assertTrue(bib.render_apa(source).startswith("Anonymous for blind review (2026)."))
        self.assertTrue(bib.render_gbt(source).startswith("ANONYMOUS FOR BLIND REVIEW."))

    def test_missing_author_does_not_invent_one(self):
        source = row(authors="", type="article", venue="Test Journal", doi="10.1234/example")
        self.assertTrue(bib.render_apa(source).startswith("*A Test Paper* (2024)."))
        self.assertTrue(bib.render_gbt(source).startswith("A Test Paper[J]."))


class ReadmeTests(unittest.TestCase):
    def test_expansion_insertion_is_idempotent(self):
        original = "# Title\n\n## 核心参考 / Core Reference\n\nCore\n\n---\n\n## 一、APA 格式\n\nOld APA\n\n---\n\n## 二、GB/T 7714—2015 格式\n\nOld GBT\n\n---\n\n## 开源协议 / License\n\nOld license\n"
        section = "## 三、扩展候选文献\n\nNew refs\n"
        once = bib.insert_expansion(original, bib.BEGIN + "\n" + section + bib.END)
        twice = bib.insert_expansion(once, bib.BEGIN + "\n" + section + bib.END)
        self.assertEqual(once, twice)
        self.assertIn("Old APA", once)
        self.assertIn("Old GBT", once)
        self.assertIn("New refs", once)
        self.assertLess(once.index("New refs"), once.index("## 开源协议 / License"))

    def test_expansion_replacement_preserves_backslashes(self):
        original = "# Title\n\n## 开源协议 / License\n\nOld license\n"
        section = bib.BEGIN + "\n## 三、扩展候选文献\n\n$\\mathcal{X}$\n" + bib.END
        once = bib.insert_expansion(original, section)
        twice = bib.insert_expansion(once, section)
        self.assertEqual(once, twice)
        self.assertIn("$\\mathcal{X}$", twice)

    def test_duplicate_begin_marker_is_rejected(self):
        original = "# Title\n\n" + bib.BEGIN + "\n" + bib.BEGIN + "\n" + bib.END + "\n\n## 专有许可 / Proprietary License\n"
        section = bib.BEGIN + "\n## 三、扩展候选文献\n" + bib.END
        with self.assertRaises(ValueError):
            bib.insert_expansion(original, section)

    def test_reversed_markers_are_rejected(self):
        original = "# Title\n\n" + bib.END + "\n" + bib.BEGIN + "\n\n## 专有许可 / Proprietary License\n"
        section = bib.BEGIN + "\n## 三、扩展候选文献\n" + bib.END
        with self.assertRaises(ValueError):
            bib.insert_expansion(original, section)

    def test_readme_has_no_legacy_open_source_claim(self):
        readme = (bib.README).read_text(encoding="utf-8")
        self.assertNotIn("open-sourced", readme)
        self.assertNotIn("本仓库以 [MIT License](LICENSE) 开源", readme)
        self.assertEqual(readme.count("## 专有许可 / Proprietary License"), 1)

    def test_legacy_blocks_match_baseline(self):
        baseline = bib.subprocess.run(
            ["git", "-C", str(REPO), "show", "2e36076:README.md"],
            check=True, capture_output=True, text=True, encoding="utf-8",
        ).stdout
        current = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertEqual(bib.legacy_core(baseline), bib.legacy_core(current))
        self.assertEqual(bib.legacy_apa(baseline), bib.legacy_apa(current))
        self.assertEqual(bib.legacy_gbt(baseline), bib.legacy_gbt(current))


class RepositoryDataTests(unittest.TestCase):
    def test_generated_data_has_expected_counts(self):
        rows = bib.read_tsv(bib.DATA)
        included = [row for row in rows if row["decision"] == "include"]
        self.assertEqual(len(rows), 720)
        self.assertEqual(len(included), 716)
        self.assertEqual(sum(row["decision"] == "exclude" for row in rows), 4)
        self.assertEqual(len({row["candidate_id"] for row in included}), 716)
        self.assertEqual(sum(bool(row["version_group"]) for row in included), 18)

    def test_generated_data_has_no_template_placeholders(self):
        rows = bib.read_tsv(bib.DATA)
        flagged = next(row for row in rows if row["candidate_id"] == "L0643")
        self.assertEqual(flagged["title"], "Bridging Theory and Biology: A Critical Review of Active Inference and the Free Energy Principle in Neural Circuits")
        self.assertFalse(any("[Your Full Name]" in row["title"] for row in rows))

    def test_manifest_uses_portable_source_name(self):
        manifest = json.loads((bib.ROOT / "data" / "expansion-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_file"], "candidates.tsv")
        self.assertFalse(Path(manifest["source_file"]).is_absolute())

    def test_check_detects_tampered_data_and_readme(self):
        rows = bib.read_tsv(bib.DATA)
        rows[0]["title"] = "Tampered title"
        with tempfile.TemporaryDirectory() as td:
            data_path = Path(td) / "expanded.tsv"
            bib.write_tsv(data_path, rows)
            report = bib.check(data_path=data_path)
        self.assertIn("data_differs_from_source", report["blocking_issues"])
        readme = (bib.README).read_text(encoding="utf-8").replace("本章收录 716 条", "本章收录 715 条", 1)
        with tempfile.TemporaryDirectory() as td:
            readme_path = Path(td) / "README.md"
            readme_path.write_text(readme, encoding="utf-8")
            report = bib.check(readme_path=readme_path)
        self.assertIn("readme_differs_from_generated", report["blocking_issues"])

    def test_check_detects_tampered_license_and_appended_text(self):
        original = (bib.README).read_text(encoding="utf-8")
        cases = [
            original.replace("Custom Proprietary License", "MIT License", 1),
            original + "\nUnexpected trailing text\n",
        ]
        for changed in cases:
            with tempfile.TemporaryDirectory() as td:
                readme_path = Path(td) / "README.md"
                readme_path.write_text(changed, encoding="utf-8")
                report = bib.check(readme_path=readme_path)
            self.assertIn("readme_differs_from_generated", report["blocking_issues"])

    def test_readme_expansion_has_expected_counts(self):
        report = bib.check()
        self.assertEqual(report["blocking_issues"], [])
        self.assertEqual(report["legacy_apa"], 272)
        self.assertEqual(report["legacy_gbt"], 272)
        self.assertEqual(report["expanded_apa"], 716)
        self.assertEqual(report["expanded_gbt"], 716)
        self.assertEqual(report["total_apa"], 988)
        self.assertEqual(report["total_gbt"], 988)


if __name__ == "__main__":
    unittest.main()
