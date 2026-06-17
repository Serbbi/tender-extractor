"""
Utilities for different parts of the pipeline.
Molecules names and variant.
CPV Prefixes.
"""

from bs4 import Tag
import unicodedata

# ---------------------------------------------------------------------------
# Molecule variants (EN + common ES forms)
# ---------------------------------------------------------------------------
MOLECULES: dict[str, list[str]] = {
    "Axitinib": [
        "axitinib",
        "axitinib acetate",
    ],
    "Abiraterone": [
        "abiraterone acetate",
        "acetato de abiraterona",
        "abiraterone",
        "abiraterona",
    ],
    "Fingolimod": [
        "fingolimod hydrochloride",
        "clorhidrato de fingolimod",
        "fingolimod",
    ],
    "Tamsulosin": [
        "tamsulosin hydrochloride",
        "clorhidrato de tamsulosina",
        "tamsulosin",
        "tamsulosina",
    ],
    "Glatiramer Acetate": [
        "acetato de glatirámero",
        "acetato de glatiramer",
        "glatiramer acetate",
        "glatirámero",
        "glatiramero",
        "glatiramer",
    ]
}

# Flat list sorted logest variant first
MOLECULE_VARIANTS: list[tuple[str, str]] = sorted(
    [
        (canonical, variant)
        for canonical, variants in MOLECULES.items()
        for variant in variants
    ],
    key=lambda t: len(t[1]),
    reverse=True,
)

# ---------------------------------------------------------------------------
# Pharmaceutical CPV prefixes
#
# 336xxxxx  Pharmaceutical products (the whole division)
# 3370xxxx  Personal care (sometimes co-listed with pharma tenders)
# ---------------------------------------------------------------------------
PHARMA_CPV_PREFIXES: tuple[str, ...] = ("336", "3370")


def is_pharma_cpv(code: str) -> bool:
    return any(code.strip().startswith(p) for p in PHARMA_CPV_PREFIXES)


def find_first(parent, names: tuple[str, ...]) -> Tag | None:
    """Find first tag matching any of the given local names (ignores namespace prefix)."""
    for el in parent.find_all(True):
        tag_name = el.name.split(":")[-1].lower()
        if tag_name in names:
            return el
    return None


def txt(el: Tag | None) -> str:
    return el.get_text(strip=True) if el else ""


def local(tag: Tag) -> str:
    return tag.name.split(":")[-1].lower()


def find_all_by_name(parent: Tag, names: tuple[str, ...]) -> list[Tag]:
    return [
        el for el in parent.find_all(True)
        if local(el) in names
    ]


def normalise(text: str) -> str:
    """Lower-case and strip diacritics."""
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def match_molecule(text: str) -> tuple[str | None, str | None]:
    """Return (canonical, matched_variant) or (None, None)."""
    norm = normalise(text)
    for canonical, variant in MOLECULE_VARIANTS:
        if normalise(variant) in norm:
            return canonical, variant
    return None, None
