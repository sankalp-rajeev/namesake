"""Fictional building blocks for cases (D-3): composite names, places, outlets, companies.

Names are composites of a given name and a surname drawn independently, so no case is
about a specific real person. Outlets and companies are invented. S-2 adds the OFAC SDN
collision check (FM-9).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    demonym: str
    country: str
    cities: tuple[str, ...]
    given: tuple[str, ...]
    common_surnames: tuple[str, ...]
    rare_surnames: tuple[str, ...]


REGIONS: tuple[Region, ...] = (
    Region(
        "Polish",
        "Poland",
        ("Gdansk", "Poznan", "Wroclaw"),
        ("Tomasz", "Katarzyna", "Piotr", "Agnieszka", "Józef"),
        ("Nowak", "Kowalczyk", "Wiśniewski"),
        ("Zabrowicz", "Kelmarski", "Ostrawiec"),
    ),
    Region(
        "Latvian",
        "Latvia",
        ("Riga", "Daugavpils", "Liepaja"),
        ("Aleksandr", "Sergei", "Natalia", "Yuri", "Ekaterina"),
        ("Kuznetsov", "Sokolov", "Bondarenko"),
        ("Volkonin", "Yarvenko", "Draganenko"),
    ),
    Region(
        "Ukrainian",
        "Ukraine",
        ("Lviv", "Odesa", "Kharkiv"),
        ("Dmitri", "Tatiana", "Andrei", "Oleksiy", "Aleksei"),
        ("Kovalenko", "Tkachenko", "Kuznetsov"),
        ("Shelvarenko", "Brovchuk", "Yaskivets"),
    ),
    Region(
        "Jordanian",
        "Jordan",
        ("Amman", "Irbid", "Zarqa"),
        ("Mohammed", "Yusuf", "Layla", "Hussein", "Fatima"),
        ("Haddad", "Darwish", "Hassan"),
        ("Qudrani", "Bensaadi", "Tamirah"),
    ),
    Region(
        "Pakistani",
        "Pakistan",
        ("Lahore", "Karachi", "Faisalabad"),
        ("Mohammed", "Ahmed", "Ayesha", "Imran", "Fatima"),
        ("Chaudhry", "Akhtar", "Malik"),
        ("Sarwarzai", "Qureshani", "Dildarani"),
    ),
    Region(
        "Brazilian",
        "Brazil",
        ("Porto Alegre", "Recife", "Curitiba"),
        ("José", "João", "Lúcia", "Conceição", "Luís"),
        ("Silva", "Santos", "Ferreira"),
        ("Valcorte", "Brandonis", "Teixedo"),
    ),
    Region(
        "Irish",
        "Ireland",
        ("Cork", "Galway", "Limerick"),
        ("Seán", "Siobhán", "Ciarán", "Niamh", "Viktor"),
        ("Murphy", "Brennan", "Byrne"),
        ("Ashgrove", "Kinnevane", "Dorrigan"),
    ),
    Region(
        "German",
        "Germany",
        ("Bremen", "Leipzig", "Dortmund"),
        ("Jürgen", "Jörg", "Günter", "Katrin", "Mikael"),
        ("Müller", "Schröder", "Becker"),
        ("Falkenrath", "Wendelborn", "Ostermeyer"),
    ),
)

# Composite names that would belong to a well-known real person; never generated (D-3, FM-9).
# S-2 adds the OFAC SDN check on top of this.
WELL_KNOWN_DENYLIST: frozenset[str] = frozenset(
    {
        "Imran Khan",
        "Sergei Ivanov",
        "Sean Kelly",
        "Mohamed Mansour",
        "Mohammed Mansour",
        "Yuri Ivanov",
        "Ahmed Hassan",
        "Mohammed Hassan",
        "Jose Silva",
    }
)

OCCUPATIONS: tuple[str, ...] = (
    "logistics manager",
    "restaurant owner",
    "civil engineer",
    "import-export trader",
    "dentist",
    "property developer",
    "accountant",
    "software consultant",
    "pharmacist",
    "car dealer",
    "construction contractor",
    "hotel manager",
)

OUTLETS: tuple[str, ...] = (
    "Harrowmere Post",
    "Calderwick Wire",
    "Tessaly Bulletin",
    "Brackenfold Courier",
    "Lowmarsh Herald",
    "Vantry Daily",
    "Esterholt Gazette",
    "Kestrelmouth Times",
    "Orrin Valley Ledger",
    "Sablemoor Chronicle",
)

COMPANIES: tuple[str, ...] = (
    "Halvarsen Trading",
    "Quillmere Logistics",
    "Ostrava Pine Holdings",
    "Bellcourt Imports",
    "Marrowgate Capital",
    "Tindale Freight",
    "Corvane Property",
    "Elmhurst Fintrade",
    "Ravensdyke Metals",
    "Pellow & Strand",
    "Vinterholm Shipping",
    "Amberlane Pharma",
)
