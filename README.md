# tourflow-sounds

Free sample libraries, packaged for **Tourflow**'s in-app downloads (SETTINGS > Sound libraries). Each library is one release, holding:
- the zip;
- the library's own licence text;
- its credit line;
- a JSON line with the size and SHA-256 that Tourflow checks.

Only libraries whose licence allows redistribution are here: **CC0, public domain and CC-BY**. Nothing non-commercial and nothing share-alike. The samples are unchanged. Tourflow's own SFZ mappings, released under CC0, are added under `Tourflow/` for libraries that ship only WAV files (VSCO 2 CE and VCSL).

| Library | Licence | Credit |
| --- | --- | --- |
| Salamander Grand Piano V3 | CC-BY 3.0 | Salamander Grand Piano by Alexander Holm, CC BY 3.0 |
| Karoryfer Growlybass | CC0 1.0 | none required |
| Karoryfer Big Rusty Drums | CC0 1.0 | none required |
| Versilian Community Sample Library (Tourflow's subset) | CC0 1.0 | none required |
| VSCO 2 Community Edition (Tourflow's subset) | CC0 1.0 | none required |

Each library's source is in `tools/manifest.json`, and the credits go with every copy. `tools/package.py` builds an archive. The `publish` workflow runs it and makes the release.
