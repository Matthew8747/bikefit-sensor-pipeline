# pipeline_v2

Tools written after the dissertation, for bringing raw recordings into the layout the notebooks read. No results or participant data are included.

| Path | What it does |
|---|---|
| `bson_to_sitejson/` | Rebuilds one sensor file per ride from raw database records. Drops names and e-mail addresses, and logs every choice. `compare_sitejson.py` and `order_check.py` test the output against an original file, packet by packet. |
| `cosmed_xml/` | Decodes breathing data from the COSMED OMNIA XML export, and checks it against the vendor's own spreadsheets. |
| `data_fixes/` | Applies agreed corrections to copies of the input spreadsheets. Originals never change. |
| `export_results.py` | Separates group-level results from rider-level files, and refuses to export a table with rider-level columns. |
| `strip_notebook_outputs.py` | Clears notebook outputs, but only once an identical executed copy is saved elsewhere. |

These tools need the private raw recordings, so the demo doesn't run them. The database converter also needs `pip install pymongo`.
