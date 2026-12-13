"""Read generator-owned revision labels from KiCad schematic title blocks."""

import re
from collections import Counter
from pathlib import Path


def revision(schematic):
    found = re.findall(r'\(rev\s+"([A-Z][0-9]+)"\s*\)', Path(schematic).read_text())
    if len(found) != 1:
        raise ValueError(f"Expected one revision in {schematic}")
    return found[0]


def summary(folders):
    names = {
        name: revision(folder / (name + ".kicad_sch"))
        for name, folder in folders.items()
    }
    base, count = Counter(names.values()).most_common(1)[0]
    labels = [
        f"{name.capitalize()} {value}" for name, value in names.items() if value != base
    ]
    if not labels:
        return f"All boards {base}"
    if count < 2 or len(labels) > 2:
        return "See individual revisions"
    return "   /   ".join(labels + [f"Others {base}"])
