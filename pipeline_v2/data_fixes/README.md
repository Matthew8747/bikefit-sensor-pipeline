# data_fixes

Makes corrected copies of the input spreadsheets. The originals, the corrected copies and the change logs are participant data, so none of them are in git.

1. `fix_inputs.py` applies general rules: converts Excel serial numbers to dates, blanks impossible dates of birth (all participants were adults), and marks cycling volume written as a distance as not reported.
2. `apply_corrections.py` applies a list of agreed corrections, one cell at a time. It stops without writing anything if a cell doesn't hold the expected value.

The notebooks read `demo/session-1-form.xlsx` and `borg/borg.xlsx`, so save the final corrected copies under those names.
