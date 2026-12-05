# Independent review — remaining Windows retry, T1848Z

**Verdict:** this four-receipt batch satisfies the reviewed preservation and accounting gates. The canonical application export reaches **154,026 / 154,026 observed nonexternal provider rows**. Complete function discovery, pseudocode correctness and software equivalence remain unknown.

**Review scope:** static review of the qualification/collection scripts and their imported accounting helpers, followed by independent hashing and reconciliation of the published evidence files. No target, native provider or hardware action was executed by this reviewer. This review did not reread pseudocode bodies on the analysis host.

## Exact evidence and scope

The final [corpus snapshot](../analysis-data/decompilation-corpus-manifest-20261205T1848Z.json) was consolidated at **2026-12-05T18:48:39.921722+00:00** and has SHA-256 `ee284841692e001dcde8d46a50b367e856f4e941e7dadaf3cb35ba48d456f9de`.

| Reference | SHA-256 |
|---|---|
| Preserved T1442Z baseline | `eb8de070639ee0f7d9b9907f807b53605643edec558db5a73d9174420e63c774` |
| Published 20-image universe | `7624ad413446a8d0fb8783e27d9941bb6668eb9a0fc472954eea00e14d6c6040` |
| Previous diagnostic audit | `65b044be3aacda1d53d38f8ae206cbca0d4f9cf7d6f944e5847a6beaa43e59cc` |
| Corrected collection script | `ccec89c3f53550171bc514dc0bd157586bb56fda682d9a68b615665c4b6bfc5d` |
| Qualification script | `268c14b9f1264143c6a75271780c87ce30e00e897d207920b234d1e317041179` |

The reviewer verified **25 publication-manifest entries**, totaling **449,214 bytes**, against their sizes and SHA-256 values. The machine-readable [review record](REMAINING_WINDOWS_RETRY_INDEPENDENT_REVIEW_2026-12-05.json) lists those inputs and **187 successful identity/accounting checks**. This counts review checks, not new unit tests or semantic contracts.

## Qualification before the bounded retry

The [qualification record](../analysis-data/remaining-windows-retry-20261205T1840Z/eligibility.json) identifies exactly the four remaining failed Windows entries. It binds the baseline, target and index identities, verifies one expected deadline per target, and checks executable section placement, x86 prologues, relevant Qt imports, the `frameRealtime` name argument and independently decoded direct callers. Caller pseudocode hashes and preserved source sections support the attribution.

The scripts retain the distinction between two metadata-restored analysis images and two exact VFS images. The images have no COFF function symbols. GUI initialization is an instruction-supported attribution; a native `setupUi` function name or full GUI semantics is not claimed.

## Closed campaign and preservation

The [campaign summary](../analysis-data/remaining-windows-retry-20261205T1840Z/campaign-summary.json) records **2026-12-05T18:41:27.180079+00:00 → 2026-12-05T18:46:53.888645+00:00**, an elapsed time of **326.708566 seconds**. The bounds are **two workers**, **180 seconds per function**, at most **600 seconds per target** and a **900-second campaign budget**. Each of the four receipts reports one requested and one written body, with no failed/external/remaining requested result.

| Image | Address | Previous bodies preserved | New body | Recorded whole-job duration |
|---|---|---:|---:|---:|
| windows-v1_5-20250511-restored | `0x4d5910` | 1,772 | 1 | 160.269 s |
| windows-v1_6-20251014-restored | `0x4da290` | 1,794 | 1 | 163.570 s |
| windows-v1_6-20260806-embedded-original | `0x4daa00` | 1,806 | 1 | 160.947 s |
| windows-v1_6-20260912-embedded-original | `0x4daa00` | 1,806 | 1 | 163.133 s |

The four accepted replacements preserve **7,178 previously successful body files**. The runner's independent preservation step rehashes old bodies at both original and cloned paths, checks historical metadata, and retains the same address set, provider/profile/layout and external classifications. These body observations are documented by the receipts and measurements; they were not repeated by this publication reviewer.

The corrected collector substitutes only accepted receipts and retains all other **25 observation records unchanged**. Original container/derivation links are preserved; their source and manifest hashes are checked during collection. For accepted replacements, index-row counts and external counts equal the baseline. The [four-transition preservation chain](../analysis-data/pseudocode-warning-preservation-chain-20261205T1848Z.json) links exact old/new index hashes and receipts.

## Reconciled final counters

| Cohort | Images | Verified body files | Nonexternal denominator | Failures | External rows |
|---|---:|---:|---:|---:|---:|
| Principal applications | 20 | 154,026 | 154,026 | 0 | 21,336 |
| Windows wrappers | 9 | 30,203 | 30,590 | 387 | 1,800 |
| Aggregate | 29 | 184,229 | 184,616 | 387 | 23,136 |

The application fraction is **100.000000% of the observed provider inventory**. The aggregate fraction is **99.790376%**. The image cohort remains **20/20 principal images across 15 distributions**. No denominator shrinks, failed row becomes external, or wrapper failure disappears to produce these values.

The [application report](../analysis-data/application-progress-20261205T1848Z.json), [aggregate report](../analysis-data/decompilation-progress-20261205T1848Z.json), [collection receipt](../analysis-data/remaining-windows-retry-20261205T1840Z/collection-receipt.json) and [remaining-work ledger](../analysis-data/remaining-work-ledger-20261205T1848Z.json) reconcile with the same snapshot. The ledger contains no residual application failure; its **387 wrapper failures** retain their separate categories. Its four latest accepted receipts point to the canonical final observations.

## Diagnostic reuse and corrected findings

The final [diagnostic audit](../analysis-data/pseudocode-warning-audit-20261205T1848Z.json) uses the unchanged scanner and rule identity. Its input-cache SHA matches the pinned T1442Z audit. It records **four newly read and hashed body files**, **four newly classified distinct SHA values**, and **184,225 earlier body diagnostics reused without reading those bodies again**.

The four new outputs have no selected diagnostic motifs. Application files with any diagnostic remain **41,327**, with **70,895 WARNING records**. This is diagnostic accounting, not proof that the new functions or other warning-free files are correct. Categories overlap and may contain false positives.

Two review findings were corrected before this final consolidation:

1. **Authenticate the prior audit.** The collector now pins the published T1442Z audit SHA before using its cache identity and snapshot/universe claims.
2. **Separate new SHA identities from new file references.** New diagnostic metadata contains one record per newly classified SHA, with all associated image/address references. `new_body_count` and `new_reference_count` have an explicit counting basis. Both happen to equal four in this batch; corpus counts remain per image/address regardless of SHA deduplication.

The final [delta](../analysis-data/pseudocode-warning-audit-delta-20261205T1848Z.json) binds the old/new audit hashes, snapshots, preservation chain and new-body metadata. The earlier preliminary consolidation was superseded by this reviewed final evidence set; no native retry was repeated to implement these two collection fixes.

## Remaining collector limitation

The collector reads `stdout_path` and `measurement_path` before classifying each receipt. A future early exception or unstarted job lacking these fields would abort consolidation rather than simply keep its baseline observation. It would receive no success credit. This is **non-blocking for the present four completed receipts**, whose required fields and linked measurements were independently checked. Handle these absent-field states explicitly before reusing this collector for a mixed-outcome campaign.

## Conclusion

The published T1848Z evidence supports closure of the **four application export deadlines**, preservation of the historical corpus and the measured fractions above. It does not establish original-source recovery, full GUI behavior, software equivalence, hardware compatibility or a new replacement-readiness score. The historical readiness estimate remains a separate assessment.
