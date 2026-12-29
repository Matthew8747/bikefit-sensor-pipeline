# cosmed_xml

Recovers breath-by-breath data from a COSMED OMNIA XML export when no spreadsheet export exists.

**How the XML stores breaths:** Test/Trial/Curve1 is base64 -> 4-byte length -> gzip (nested) -> a .NET BinaryFormatter object, with one record per breath. `nrbf.py` reads that format using only the standard library. Names and dates of birth in the XML are encrypted, and this code never reads or writes them.

| File | What it does |
|---|---|
| `nrbf.py` | Minimal MS-NRBF reader |
| `cosmed_xml.py` | Decodes tests and derives the gas-exchange values (formulas are in the docstring) |
| `xml_to_xlsx.py` | Writes one test in OMNIA's spreadsheet layout, with personal cells blank |
| `validate_against_xlsx.py` | Rebuilds every test that has an OMNIA spreadsheet and reports differences by column |
| `make_missing_cosmed.py` | Fills in missing rides. Writes nothing unless the match to a rider is unambiguous |

**Left blank:** VE/VO2, VE/VCO2, energy use, fat, carbohydrate and other derived columns, plus gender, age, names and date of birth.
