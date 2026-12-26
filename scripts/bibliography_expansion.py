#!/usr/bin/env python3
"""Build and validate the curated reference expansion for the repository README."""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "expanded_candidates.tsv"
MANIFEST = ROOT / "data" / "expansion-manifest.json"
README = ROOT / "README.md"
BASELINE = "2e36076"
EXISTING_IDS = {"L0276", "L0106", "L0083", "L0084"}
BEGIN = "<!-- BEGIN EXPANDED REFERENCES -->"
END = "<!-- END EXPANDED REFERENCES -->"
LICENSE_SECTION = """## 专有许可 / Proprietary License

本仓库当前版本采用 [Custom Proprietary License](LICENSE)，版权 © 2026 Across2005，自 2026-11-27 起生效。允许公开浏览与学术引用；未经权利人书面许可，不得复制、修改、分发或商业使用。历史版本曾依 MIT 发布，已授予的权利不追溯撤销，完整文本见 [LICENSES/MIT.txt](LICENSES/MIT.txt)。第三方文献与元数据仍受各自权利约束。 / The current version is licensed under the [Custom Proprietary License](LICENSE), effective 2026-11-27. Public viewing and academic citation are permitted; copying, modification, distribution, and commercial use require prior written permission. Historical MIT releases remain governed by their original license; see [LICENSES/MIT.txt](LICENSES/MIT.txt). Third-party works and metadata retain their respective rights."""
CATEGORY_ORDER = [
    "哲学·技术哲学与STS",
    "文化研究与传媒",
    "马克思主义与政治经济学",
    "哲学·心灵认知与科学哲学",
    "语言学与符号学",
    "数学·概率与优化",
    "推理系统与工程",
    "机器学习与人工智能",
    "AI 治理与负责任创新",
    "复杂系统与多智能体",
]
TYPE_MARK = {
    "article": "J",
    "review": "J",
    "editorial": "J",
    "book-review": "J",
    "book": "M",
    "book-chapter": "M//",
    "conference-paper": "C",
    "conference-abstract": "C",
    "preprint": "EB/OL",
    "report": "R",
    "dissertation": "D",
    "dataset": "DB/OL",
    "software": "CP/OL",
    "supplementary-materials": "EB/OL",
    "peer-review": "EB/OL",
    "other": "EB/OL",
}
PARTICLES = {"al", "bin", "da", "de", "del", "della", "der", "di", "dos", "du", "la", "le", "van", "von", "ten", "ter"}
CHINESE_SURNAMES = {
    "bai", "bao", "bei", "bi", "bo", "cai", "cao", "chang", "chen", "cheng", "chu", "cui", "dai", "deng", "ding", "dong", "du", "duan", "fan", "fang", "feng", "fu", "gao", "gong", "gu", "guan", "guo", "han", "hao", "he", "hong", "hou", "hu", "hua", "huang", "hui", "jia", "jiang", "jin", "jing", "kang", "ke", "kong", "lai", "lan", "le", "li", "lian", "liang", "liao", "lin", "ling", "liu", "long", "lou", "lu", "luo", "lv", "ma", "mai", "mao", "mei", "meng", "mi", "miao", "min", "ming", "mo", "mu", "ni", "nian", "ning", "ou", "pan", "pang", "pei", "peng", "qi", "qian", "qiang", "qin", "qing", "qiu", "qu", "quan", "ran", "rao", "ren", "rong", "ru", "ruan", "rui", "sen", "sha", "shan", "shang", "shao", "shen", "sheng", "shi", "shu", "shui", "si", "song", "su", "sui", "sun", "tan", "tang", "tao", "tian", "tong", "wan", "wang", "wei", "wen", "wu", "xi", "xia", "xian", "xiang", "xiao", "xie", "xin", "xing", "xiong", "xu", "xuan", "xue", "yan", "yang", "yao", "ye", "yi", "yin", "ying", "yong", "you", "yu", "yuan", "yue", "yun", "zeng", "zha", "zhai", "zhan", "zhang", "zhao", "zhen", "zheng", "zhi", "zhong", "zhou", "zhu", "zhuang", "zhuo", "zi", "zong", "zou", "zu",
}
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
AUTHOR_OVERRIDES = {
    "chen bo": ("Chen", "Bo"),
    "qian yang": ("Qian", "Yang"),
    "yao xie": ("Yao", "Xie"),
    "jing ma": ("Jing", "Ma"),
    "feng bao": ("Feng", "Bao"),
    "chen yutao": ("Chen", "Yutao"),
    "tan zhi‐xuan": ("Tan", "Zhi‐Xuan"),
    "zheng yong": ("Yong", "Zheng-Xin"),
    "汉青 丁": ("Ding", "Hanqing"),
    "曼琦 张": ("Zhang", "Manqi"),
    "刘海波": ("Liu", "Haibo"),
    "刘海涛": ("Liu", "Haitao"),
    "杨世宇": ("Yang", "Shiyu"),
}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    for row in rows:
        for key, value in row.items():
            if isinstance(value, str):
                row[key] = value.replace("\r\n", "\n").replace("\r", "\n")
    return rows


def norm_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").casefold()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", value)


def normalize_doi(value: str) -> str:
    value = (value or "").strip().casefold()
    value = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi\s*:\s*)", "", value)
    return value.rstrip("。；;，,")


def extract_arxiv(value: str) -> str:
    value = value or ""
    patterns = [
        r"10\.48550/arxiv\.(\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})",
        r"arxiv\s*:\s*(\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})",
        r"arxiv\.org/abs/(\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})",
    ]
    for pattern in patterns:
        match = re.search(pattern, value, re.I)
        if match:
            return match.group(1)
    return ""


def clean_url(value: str) -> str:
    return (value or "").strip().rstrip("。；;，,")


def source_url(source: dict[str, str]) -> str:
    arxiv = extract_arxiv(" ".join([source.get("arxiv_id", ""), source.get("doi", ""), source.get("url", "")]))
    if source.get("type") == "preprint" and arxiv:
        return f"https://arxiv.org/abs/{arxiv}"
    doi = normalize_doi(source.get("doi", ""))
    if doi:
        return f"https://doi.org/{doi}"
    return clean_url(source.get("url", ""))


def classify(source: dict[str, str]) -> str:
    cid = source.get("candidate_id", "")
    clusters = source.get("clusters", "")
    query = source.get("queries", "")
    if cid == "L0013":
        return "推理系统与工程"
    if cid == "L0205":
        return "哲学·心灵认知与科学哲学"
    if clusters.startswith("A_"):
        return "机器学习与人工智能"
    if clusters.startswith("B_"):
        return "语言学与符号学"
    if clusters.startswith("C_"):
        return "哲学·心灵认知与科学哲学"
    if clusters.startswith("E_"):
        return "文化研究与传媒"
    if clusters.startswith("D_"):
        if "responsible innovation" in query:
            return "AI 治理与负责任创新"
        if "philosophy of technology" in query or "technical autonomy" in query:
            return "哲学·技术哲学与STS"
        return "马克思主义与政治经济学"
    if clusters.startswith("F_"):
        if "retrieval augmented" in query or "inference engineering" in query:
            return "推理系统与工程"
        if "AI ecosystems" in query:
            return "AI 治理与负责任创新"
        return "复杂系统与多智能体"
    return "待分类"


def decide_rows(rows: list[dict[str, str]], excluded_ids: set[str], selected_ids: set[str] | None = None) -> list[dict[str, str]]:
    selected_ids = selected_ids or set()
    decided = []
    groups: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for source in rows:
        item = dict(source)
        item["title"] = clean_title(source)
        item["decision"] = "exclude" if source["candidate_id"] in excluded_ids else "include"
        item["exclusion_reason"] = "existing_readme" if item["decision"] == "exclude" else ""
        item["category"] = classify(source) if item["decision"] == "include" else ""
        item["selected_flag"] = "yes" if source["candidate_id"] in selected_ids else "no"
        item["version_group"] = ""
        decided.append(item)
        if item["decision"] == "include":
            groups[norm_text(source["title"])].append(item)
    version_groups = [group for group in groups.values() if len(group) > 1]
    for index, group in enumerate(sorted(version_groups, key=lambda g: min(x["candidate_id"] for x in g)), 1):
        for item in group:
            item["version_group"] = f"V{index:02d}"
    return decided


def split_authors(raw: str) -> list[str]:
    return [part.strip() for part in re.split(r"[；;]", raw or "") if part.strip()]


def clean_title(source: dict[str, str]) -> str:
    title = source.get("title", "").strip()
    title = re.sub(r"\s+Author:\s*\[Your Full Name\]\s+Affiliation:.*$", "", title, flags=re.I)
    return title.strip()


def normalize_cjk_name(name: str) -> str:
    tokens = re.findall(r"[\u4e00-\u9fff]+", name)
    if len(tokens) == 2 and len(tokens[0]) >= 2 and len(tokens[1]) == 1:
        return tokens[1] + tokens[0]
    return re.sub(r"\s+", "", name)


def author_parts(name: str) -> tuple[str, str]:
    name = name.strip().strip(".")
    override = AUTHOR_OVERRIDES.get(name.casefold())
    if override:
        return override
    if re.search(r"[\u4e00-\u9fff]", name):
        return normalize_cjk_name(name), ""
    if "," in name:
        last, given = name.split(",", 1)
        last = last.strip()
        if last.islower():
            last = last[:1].upper() + last[1:]
        elif last.isupper():
            last = last.title()
        return last, given.strip()
    tokens = name.split()
    if len(tokens) == 1:
        last = name
        if last.islower():
            last = last[:1].upper() + last[1:]
        elif last.isupper():
            last = last.title()
        return last, ""
    if len(tokens) == 2 and tokens[0].casefold() in CHINESE_SURNAMES and tokens[1].casefold() not in CHINESE_SURNAMES:
        return tokens[0][:1].upper() + tokens[0][1:], tokens[1]
    last_start = len(tokens) - 1
    while last_start > 1 and tokens[last_start - 1].casefold() in PARTICLES:
        last_start -= 1
    suffix = []
    if tokens[-1].casefold().rstrip(".") in SUFFIXES:
        suffix = [tokens[-1]]
        tokens = tokens[:-1]
        last_start = min(last_start, len(tokens) - 1)
    last = " ".join(tokens[last_start:] + suffix)
    if last.islower():
        last = last[:1].upper() + last[1:]
    elif last.isupper():
        last = last.title()
    given = " ".join(tokens[:last_start])
    return last, given


def initials(given: str) -> str:
    tokens = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿĄ-ćĘ-ŁŃÓ-śŹŻĄ-źż]+(?:[‐‑‒–—-][A-Za-zÀ-ÖØ-öø-ÿĄ-ćĘ-ŁŃÓ-śŹŻĄ-źż]+)*", given)
    return " ".join("-".join(part[0].upper() + "." for part in re.split(r"[‐‑‒–—-]", token)) for token in tokens)


def apa_authors(raw: str) -> str:
    names = split_authors(raw)
    if not names:
        return ""
    if len(names) == 1 and names[0].casefold().startswith("anonymous"):
        return names[0]
    if names and names[0].casefold().startswith("workshop, bigscience"):
        return "BigScience Workshop et al."
    formatted = []
    for name in names:
        last, given = author_parts(name)
        ini = initials(given)
        formatted.append(f"{last}, {ini}".rstrip(", "))
    if len(formatted) == 1:
        return formatted[0]
    if len(formatted) == 2:
        return f"{formatted[0]}, & {formatted[1]}"
    if len(formatted) > 20:
        return ", ".join(formatted[:19]) + ", … " + formatted[-1]
    return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"


def gbt_authors(raw: str) -> str:
    names = split_authors(raw)
    if not names:
        return ""
    if len(names) == 1 and names[0].casefold().startswith("anonymous"):
        return names[0].upper()
    if names and names[0].casefold().startswith("workshop, bigscience"):
        return "BIGSCIENCE WORKSHOP, 等"
    formatted = []
    for name in names[:3]:
        last, given = author_parts(name)
        formatted.append(f"{last.upper()} {initials(given).replace('.', '')}".strip())
    if len(names) > 3:
        return ", ".join(formatted) + ", 等"
    return ", ".join(formatted)


def title_punctuated(title: str) -> str:
    title = title.strip()
    return title if title.endswith(("?", "!", ".")) else title + "."


def render_apa(source: dict[str, str]) -> str:
    title = clean_title(source)
    year = source["year"].strip()
    authors = apa_authors(source.get("authors", ""))
    if authors:
        line = f"{authors} ({year}). *{title}*" + ("" if title.endswith(("?", "!", ".")) else ".")
    else:
        line = f"*{title}* ({year})."
    typ = source.get("type", "")
    venue = source.get("venue", "").strip().rstrip(".")
    url = source_url(source)
    if typ == "preprint":
        arxiv = extract_arxiv(" ".join([source.get("arxiv_id", ""), source.get("doi", ""), source.get("url", "")]))
        if arxiv:
            line += " arXiv preprint."
            venue = ""
        else:
            line += " Preprint." + (f" *{venue}*." if venue and venue.casefold() not in {"arxiv", "arxiv preprint"} else "")
    elif typ == "book":
        if venue:
            line += f" {venue}."
    elif typ == "book-chapter":
        if venue:
            line += f" In *{venue}*."
    elif typ in {"dataset", "software", "supplementary-materials", "peer-review"}:
        label = {
            "dataset": "[Dataset]",
            "software": "[Computer software]",
            "supplementary-materials": "[Supplementary materials]",
            "peer-review": "[Peer review]",
        }[typ]
        line += f" {label}" + (f" {venue}." if venue else ".")
    elif venue:
        line += f" *{venue}*."
    if url:
        line += f" {url}"
    return line.rstrip()


def render_gbt(source: dict[str, str]) -> str:
    title = clean_title(source)
    year = source["year"].strip()
    authors = gbt_authors(source.get("authors", ""))
    mark = TYPE_MARK.get(source.get("type", ""), "EB/OL")
    typ = source.get("type", "")
    venue = source.get("venue", "").strip().rstrip(".")
    url = source_url(source)
    if typ == "preprint":
        arxiv = extract_arxiv(" ".join([source.get("arxiv_id", ""), source.get("doi", ""), source.get("url", "")]))
        if arxiv:
            venue = ""
        elif venue.casefold() in {"arxiv", "arxiv preprint"}:
            venue = ""
    line = f"{authors}. {title}[{mark}]." if authors else f"{title}[{mark}]."
    if venue:
        line += f" {venue}, {year}."
    else:
        line += f" {year}."
    if url:
        line += f" {url}"
    return line.rstrip() + ("." if not line.endswith(".") else "")


def render_expansion(rows: list[dict[str, str]]) -> str:
    included = [row for row in rows if row["decision"] == "include"]
    categories: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for row in included:
        categories[row["category"]].append(row)
    lines = [
        BEGIN,
        "## 三、扩展候选文献 / Expanded Candidate References",
        "",
        f"本章收录 {len(included)} 条新增候选，均为元数据级整理；未逐条核验全文、卷期或页码，缺失字段不补造。与现有书目精确重合的 4 条已排除。 / This section contains metadata-level candidate records only; missing fields are not invented.",
        "",
    ]
    for category in CATEGORY_ORDER:
        items = sorted(categories.get(category, []), key=lambda x: (x["authors"].casefold(), x["year"], x["title"].casefold()))
        if not items:
            continue
        lines.append(f"### {category}（{len(items)}）")
        lines.append("")
        for item in items:
            lines.append(f"- **APA**: {render_apa(item)}")
            lines.append(f"  - **GB/T 7714**: {render_gbt(item)}")
        lines.append("")
    version_groups: dict[str, list[dict[str, str]]] = collections.defaultdict(list)
    for item in included:
        if item["version_group"]:
            version_groups[item["version_group"]].append(item)
    if version_groups:
        lines.extend(["### 同题名版本说明 / Same-title Version Notes", ""])
        for group_id in sorted(version_groups):
            items = sorted(version_groups[group_id], key=lambda x: (x["year"], x["candidate_id"]))
            title = items[0]["title"]
            descriptions = "；".join(f"{x['year']} {x['type']}（{x['candidate_id']}）" for x in items)
            lines.append(f"- {title}：{descriptions}。分别著录，未合并。")
        lines.append("")
    lines.append(END)
    return "\n".join(lines)


def insert_expansion(readme: str, section: str) -> str:
    begin_count = readme.count(BEGIN)
    end_count = readme.count(END)
    if begin_count or end_count:
        if begin_count != 1 or end_count != 1 or readme.index(BEGIN) > readme.index(END):
            raise ValueError("README expansion markers must occur once and in order")
        return re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _match: section, readme, count=1, flags=re.S)
    license_heading = re.search(r"^## (?:开源协议|许可|专有许可).*$", readme, re.M)
    if not license_heading:
        raise ValueError("README license heading not found")
    return readme[:license_heading.start()].rstrip() + "\n\n" + section + "\n\n" + readme[license_heading.start():]


def render_readme(rows: list[dict[str, str]]) -> str:
    text = insert_expansion(baseline_readme(), render_expansion(rows))
    license_heading = re.search(r"^## (?:开源协议|许可|专有许可).*$", text, re.M)
    if not license_heading:
        raise ValueError("README license heading not found")
    return text[:license_heading.start()].rstrip() + "\n\n" + LICENSE_SECTION + "\n"


def legacy_core(text: str) -> str:
    return text.split("## 核心参考 / Core Reference", 1)[1].split("\n---\n", 1)[0]


def legacy_apa(text: str) -> str:
    return text.split("## 一、APA", 1)[1].split("\n---\n", 1)[0]


def legacy_gbt(text: str) -> str:
    return text.split("## 二、GB/T", 1)[1].split("\n---\n", 1)[0]


def baseline_readme() -> str:
    result = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASELINE}:README.md"], check=True, capture_output=True, text=True, encoding="utf-8")
    return result.stdout


def write_tsv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = [
        "candidate_id", "clusters", "queries", "title", "authors", "year", "venue", "doi", "arxiv_id", "url", "type", "score", "duplicate_count", "verification_status",
        "decision", "exclusion_reason", "category", "version_group", "selected_flag",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({field: row.get(field, "") for field in fields} for row in rows)


def prepare(source: Path, selection: Path) -> tuple[list[dict[str, str]], dict]:
    source_rows = read_tsv(source)
    selection_rows = read_tsv(selection)
    selected_ids = {row["source_id"] for row in selection_rows if row["source_id"] != "manual"}
    rows = decide_rows(source_rows, EXISTING_IDS, selected_ids)
    included = [row for row in rows if row["decision"] == "include"]
    manifest = {
        "source_file": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "candidate_rows": len(rows),
        "included": len(included),
        "excluded_existing": len(rows) - len(included),
        "excluded_ids": sorted(EXISTING_IDS),
        "category_counts": dict(collections.Counter(row["category"] for row in included)),
        "type_counts": dict(collections.Counter(row["type"] for row in included)),
        "verification_status_counts": dict(collections.Counter(row["verification_status"] for row in included)),
        "missing_authors": [row["candidate_id"] for row in included if not row["authors"]],
        "missing_venue": [row["candidate_id"] for row in included if not row["venue"]],
        "missing_doi": [row["candidate_id"] for row in included if not row["doi"]],
        "version_groups": {
            group: [row["candidate_id"] for row in included if row["version_group"] == group]
            for group in sorted({row["version_group"] for row in included if row["version_group"]})
        },
        "selected_candidate_count": sum(row["selected_flag"] == "yes" for row in included),
    }
    return rows, manifest


def build(source: Path, selection: Path) -> None:
    rows, manifest = prepare(source, selection)
    write_tsv(DATA, rows)
    manifest["data_sha256"] = hashlib.sha256(DATA.read_bytes()).hexdigest()
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    readme = render_readme(rows)
    README.write_text(readme, encoding="utf-8", newline="\n")


def check(data_path: Path = DATA, readme_path: Path = README) -> dict:
    rows = read_tsv(data_path)
    included = [row for row in rows if row["decision"] == "include"]
    readme = readme_path.read_text(encoding="utf-8")
    baseline = baseline_readme()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    errors = []
    if hashlib.sha256(data_path.read_bytes()).hexdigest() != manifest.get("data_sha256"):
        errors.append("data_differs_from_source")
    if len(rows) != 720:
        errors.append(f"candidate_rows={len(rows)}")
    if len(included) != 716:
        errors.append(f"included={len(included)}")
    if len({row["candidate_id"] for row in rows}) != len(rows):
        errors.append("duplicate_candidate_id")
    excluded = [row["candidate_id"] for row in rows if row["decision"] == "exclude"]
    if set(excluded) != EXISTING_IDS or len(excluded) != 4:
        errors.append("excluded_ids_mismatch")
    selected_ids = {row["candidate_id"] for row in rows if row["selected_flag"] == "yes"}
    regenerated = decide_rows(rows, EXISTING_IDS, selected_ids)
    for actual, expected in zip(rows, regenerated):
        for field in ("title", "decision", "exclusion_reason", "category", "version_group", "selected_flag"):
            if actual.get(field, "") != expected.get(field, ""):
                errors.append(f"derived_field_mismatch:{actual.get('candidate_id')}:{field}")
                break
    if legacy_core(readme) != legacy_core(baseline):
        errors.append("legacy_core_changed")
    if legacy_apa(readme) != legacy_apa(baseline):
        errors.append("legacy_apa_changed")
    if legacy_gbt(readme) != legacy_gbt(baseline):
        errors.append("legacy_gbt_changed")
    expected_readme = render_readme(rows)
    if readme != expected_readme:
        errors.append("readme_differs_from_generated")
    expected_section = render_expansion(rows)
    if readme.count(BEGIN) != 1 or readme.count(END) != 1 or readme.index(BEGIN) > readme.index(END):
        errors.append("marker_error")
        actual_section = ""
    else:
        actual_section = readme[readme.index(BEGIN):readme.index(END) + len(END)]
    if actual_section != expected_section:
        errors.append("readme_differs_from_generated")
    expansion = actual_section[len(BEGIN):-len(END)] if actual_section else ""
    apa_count = expansion.count("- **APA**:")
    gbt_count = expansion.count("- **GB/T 7714**:")
    if apa_count != 716 or gbt_count != 716:
        errors.append(f"expansion_counts apa={apa_count} gbt={gbt_count}")
    category_counts = collections.Counter(row["category"] for row in included)
    if dict(category_counts) != manifest.get("category_counts"):
        errors.append("manifest_category_counts_mismatch")
    version_groups = {row["version_group"] for row in included if row["version_group"]}
    manifest_versions = manifest.get("version_groups", {})
    if len(version_groups) != 8 or set(manifest_versions) != version_groups:
        errors.append("version_groups_mismatch")
    for group, ids in manifest_versions.items():
        expected_ids = [row["candidate_id"] for row in included if row["version_group"] == group]
        if ids != expected_ids:
            errors.append(f"version_group_members_mismatch:{group}")
    report = {
        "candidate_rows": len(rows),
        "included": len(included),
        "excluded_existing": len(rows) - len(included),
        "legacy_apa": legacy_apa(readme).count("\n- "),
        "legacy_gbt": legacy_gbt(readme).count("\n- "),
        "expanded_apa": apa_count,
        "expanded_gbt": gbt_count,
        "total_apa": legacy_apa(readme).count("\n- ") + apa_count,
        "total_gbt": legacy_gbt(readme).count("\n- ") + gbt_count,
        "core": 1,
        "category_counts": dict(category_counts),
        "version_groups": len(version_groups),
        "blocking_issues": errors,
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    build_parser = sub.add_parser("build")
    build_parser.add_argument("--source", type=Path, required=True)
    build_parser.add_argument("--selection", type=Path, required=True)
    sub.add_parser("check")
    args = parser.parse_args()
    if args.command == "build":
        build(args.source, args.selection)
        print("README expansion built")
        return 0
    report = check()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["blocking_issues"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
