# Columnar export + query API spec - wave 1

Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab. OSF: 10.17605/OSF.IO/EJZV4.

## Columnar export
- Canonical stored form: processed `csv.gz` / `json.gz` per dataset
  under `data/bulk/<source>/` (SA: `data/bulk_sa/`, NC quarantined).
- `tools/export_columnar.py` lists every exportable dataset with
  bytes + SHA-256. Parquet: written only if `pyarrow` is installed;
  it is NOT installed in this environment, so no parquet is claimed.
  Parquet spec when enabled: one file per dataset, dictionary-encoded
  string columns, row-group = one source file, schema = source header
  verbatim, provenance sidecar = the bulk_index entry (licence, hash,
  retrieved). NC quarantine excluded unless explicitly requested for
  private non-commercial use.

## Query API (local reference implementation, no server claimed)
`tools/query_api.py --sector climate|--source ucdp|--bucket bulk_sa|
--country India|--text treaty` returns JSON:
`{count, unknown, entries:[{path, source, bucket, licence, sectors,
coverage, denominator, gap, rows, bytes, sha256, retrieved,
commercial_redistribution}], country?}`.
Rules: read-only; unknown filter = `count 0, unknown true`, never
invented rows; every entry carries licence + hash (citation + hash
checks); NC entries are labelled `commercial_redistribution: false`.
A hosted HTTP API is future work and is not claimed here.

## Offline packs / download builder
`tools/build_offline_packs.py --sector climate|--country india
--out pack.zip [--with-data]`: report pages + bulk_index slice +
hashes. NC quarantine is never included. The PWA download builder
(section 20) builds the same slice client-side as a Blob download.
