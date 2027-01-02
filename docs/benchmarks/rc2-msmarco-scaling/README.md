# CoreQuarry RC.2 — MS MARCO scaling on Apple M1 Pro

**Interim maintainer development report · 2 January 2027 · measured 100k, 250k and 500k; 1M pending**

This follows the [original RC.2 100k benchmark](../rc2-msmarco-100k/README.md). The corpus grows by nested prefixes of a verified one-million-vector dataset while keeping the first 100 tuning queries, source revisions, numerical dimension and search settings fixed. This is a preliminary numerical-retrieval scaling study, not a held-out relevance evaluation or a universal comparison of engines.

## Highlights

- FP32 HNSW mean query latency rises from 1.052 to **1.310 ms** (1.24x) for a fivefold corpus increase, at fixed efSearch=150. Exact-neighbour recall falls from 98.3% to 96.8%.
- Relaxed HARE rises from 1.450 to **5.833 ms** (4.02x) at fixed C200. Its exact-neighbour recall is 98.6%, 98.4% and 98.7% across the three sizes; the measured variation is small, not a statistical guarantee.
- HARE's native coarse scoring rate remains approximately 98–102 million compressed vector scores/s, while its selection stage grows and fixed-size residual refinement stays near 0.25–0.28 ms.
- The FP32 HNSW graph remains the faster tested query path. HARE has lower measured benchmark-process RSS and avoids graph construction. These are complementary trade-offs rather than an overall winner.

![Mean query latency versus corpus size](latency.svg)

## 1. Experimental controls and corpus provenance

| Parameter | Value |
|---|---|
| CoreQuarry | [v1.0.0-rc.2](https://github.com/re-Isearch/CoreQuarry/releases/tag/v1.0.0-rc.2), `67325d46c386649508367e6efce027432ad02f7d` |
| Schmate | [corequarry-v1.0.0-rc.2](https://github.com/re-Isearch/Schmate/releases/tag/corequarry-v1.0.0-rc.2), `05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8` |
| Hardware | Apple M1 Pro, 16 GiB unified memory; macOS; external PCIe SSD, case-sensitive APFS (D50) |
| Embeddings | BGE-large-en-v1.5 Q8_0 GGUF, normalized float vectors, D1024 |
| Sampling | Deterministic relevance-enriched BEIR/MS MARCO passage prefixes, seed 20261225 |
| Query set | Same first 100 tuning queries for every size; 2,000 original query records preserved |
| HNSW | FP32, M=16, efConstruction=200, efSearch=150, k=C=10; one timing pass; three warmup queries |
| HARE | R6, QU8/T16 native NEON precise and relaxed, k=10, C=200; three randomized warm repetitions per query |
| Scope | Serial numerical search, no embedding inference; elapsed times exclude exhaustive oracle and corpus preparation |

The pinned [MS MARCO preparation tool](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/tools/prepare_msmarco.py) orders mandatory passages first and seeded distractors afterward. The 1M preparation retained 7,433 mandatory passages from 6,980 eligible development queries; it reserved 43 official test queries. Maintainer verification confirmed the original source hashes, the original 100k passage IDs and text as an exact prefix, and identical query identities, order and text.

The original 100k vectors and 2,000 query vectors are preserved **byte for byte**. The RC.2 exporter generated exactly the additional 900k passages from the suffix of the verified 1M text, with the same model and document prefix. A new 4,100,000,000-byte corpus was assembled and every fvecs record dimension and count was checked. The original 8,200,000-byte query file was copied unchanged. The tail export took 25,969.01 s (7 h 12 min 49 s) and no blank lines were skipped. This is embedding generation, not index build time.

**Two-exporter provenance:** the original exporter and RC.2 exporter have different binary hashes. The pilot on identical inputs matched 255/256 passage vectors and 56/128 query vectors bitwise. Maximum observed L2 difference was 0.00051515 for passages and 0.00081464 for queries; minimum cosine similarities were 0.9999998673 and 0.9999996682. These small differences may still affect near ties. We deliberately kept the old 100k and all old queries unchanged; the study has a documented exporter boundary at row 100,000. It is not a homogeneous bitwise-identical export, and a homogeneous re-export is a possible sensitivity control. The original model hash and all four recorded tail inputs were reverified after export.

| File | SHA-256 |
|---|---|
| Assembled 1M base.fvecs | `fc08866ea404655aee8bacdad2d5f4f1a2e37da8545a7323518a282843be525a` |
| Original queries.fvecs (unchanged) | `91bcf9d141d4aa93e532fdfdaf9f961abb644f930679c504ea628f1bda67cba7` |
| Original 100k base.fvecs | `4bfdc5e7de741fc6da80040072625ec1004d733ee978628e7a26c09624177e3a` |
| Model | `3475a261c0c52536503b8266ea94c6c76a3b282f0ce5d0b12452288ee7eff48a` |
| Original exporter | `567eec55f56370280fcaf0c04e493254f47a47c0eb6f936f859f357ca0bb74cb` |
| RC.2 exporter | `d16e501c110dd630a5bc8fb44e0e6ac0e8c8433d25d81dd68ae5bf30c6347ace` |
| 900k tail text | `b16b2fdb924aa453e8e2a82f4f2f356a4925d02021a867694b6bf0a8506f1f4b` |
| 1M preparation manifest | `ec1c626acf3a2eb86884f4a2ab48c57facd1d242c6f0a6561556c8d52886e254` |

See [dataset-provenance.json](dataset-provenance.json) for the recorded pilot errors, hashes and assembly metadata. This is a transcription of maintainer-supplied evidence, not the complete local embedding manifest or a download of the vectors.

## 2. Fixed-parameter retrieval results

| Corpus | HNSW mean ms | HNSW p95 ms | HARE relaxed mean ms | HARE relaxed p95 ms | HARE precise mean ms | HARE precise p95 ms |
|---:|---:|---:|---:|---:|---:|---:|
| 100k | 1.052 | 1.347 | 1.450 | 1.489 | 1.539 | 1.594 |
| 250k | 1.189 | 1.557 | 3.114 | 3.261 | 3.329 | 3.473 |
| 500k | 1.310 | 1.807 | 5.833 | 6.020 | 6.263 | 6.488 |
| 1M | Pending | Pending | Pending | Pending | Pending | Pending |

HNSW serial QPS is 950.3, 841.4 and 763.5. HARE relaxed reciprocal-mean QPS is 689.6, 321.2 and 171.5; these are not concurrent load tests. HNSW p95 is over 100 timed queries and HARE p95 is pooled over 300 timings of those same 100 distinct queries.

At 500k HNSW latency is 24.5% higher than at 100k; HARE relaxed is 302.2% higher, precise 306.8% higher. HNSW is faster at every measured fixed setting. The two methods' warmups, arithmetic, refinement and timing boundaries are not identical, and retrieval quality is not matched.

## 3. Exact-neighbour fidelity

![Exact-neighbour recall](recall.svg)

| Corpus | FP32 HNSW final recall@10 | HARE final recall@10 (both NEON policies) | HARE oracle shortlist ceiling |
|---:|---:|---:|---:|
| 100k | 98.3% | 98.6% | 99.8% |
| 250k | 97.0% | 98.4% | 99.7% |
| 500k | 96.8% | 98.7% | 99.8% |
| 1M | Pending | Pending | Pending |

At 500k, HNSW recovers 968 of 1,000 exact top-10 positions, HARE 987. HARE's shortlist contains 998. Its refined overlap with the checked FP64 HARE control is 1.0 throughout these selected cases, not a claim of 100% exact recall or equal ordered ranks between all methods. The source harnesses both use exhaustive normalized squared L2, but HNSW stores accumulated distances as float for ranking while HARE retains double; near ties can differ. The exact oracle is recomputed for each corpus size. Retrieval quality is numerical overlap, not MS MARCO relevance recall or nDCG.

These are 100 distinct tuning queries, not independent holdout queries or 300 independent quality observations. The new 100k control uses the first 100 out of the original 1,000 tuning queries; its recall is not a regression from the published Q1000 result. Comparable-recall sweeps of efSearch and C and evaluation against a shared exact oracle are future work. No statistical significance or monotonic quality trend is claimed.

## 4. HARE scan and refinement

![Coarse scanner throughput](scan-throughput.svg)

| Relaxed HARE stage | 100k | 250k | 500k |
|---|---:|---:|---:|
| Query encoding ms | 0.002641 | 0.002918 | 0.002941 |
| Table preparation ms | 0.012248 | 0.012196 | 0.011969 |
| Coarse scan ms | 1.022531 | 2.494302 | 4.919637 |
| Selection ms | 0.161892 | 0.333141 | 0.614264 |
| Residual refinement ms | 0.250742 | 0.270988 | 0.283460 |
| Coarse scoring (million scores/s) | 97.80 | 100.23 | 101.63 |

The relaxed scan time grows 4.81x for 5x as many vectors. Measured rate is stable, with a small increase rather than a noticeable decline; the regular packed scan is approximately linear on this range. These are compressed-estimator scores using query LUTs, **not** 1,024 FP32 multiply-add pairs per vector. The fixed C200 residual work changes much less than scan/selection.

Matched same-run scalar T16 to NEON T16 relaxed end-to-end speedup is 4.46x at 100k, 4.91x at 250k and 5.08x at 500k; the policy, representation and refinement are unchanged. The 500k lab reported successful poisoned-preflight score-buffer coverage and independent scalar QU8 comparisons. This is a kernel correctness and performance check, not relevance validation. [Selected kernel CSV rows](hare-neon-selected.csv) include precise and relaxed scalar controls and NEON rows. The complete ten-case local CSVs and per-query arrays were not supplied with this update.

## 5. Construction, encoding and memory

| Corpus | HNSW build s | HARE lab encode s | HARE diagnostic packing s | HNSW oracle s | HARE oracle s |
|---:|---:|---:|---:|---:|---:|
| 100k | 141.694 | 1.276 | 0.020 | 9.127 | 9.208 |
| 250k | 391.426 | 3.156 | 0.050 | 22.940 | 22.387 |
| 500k | 848.664 | Not supplied | Not supplied | 44.652 | 44.319 |

HNSW construction grows 5.99x from 100k to 500k. HARE lab encoding grows 2.47x from 100k to 250k; 500k encoding and packing logs are not supplied, so no value is inferred. HARE lab encoding/packing and HNSW graph construction are fundamentally different operations, neither a standardized durable-index creation benchmark. The 500k HARE whole-process wall time is 136.89 s including oracle, full matrix, verification and setup; it is not index encoding time or per-query latency.

![Peak process RSS](rss.svg)

| Corpus | HNSW peak RSS GiB | HARE lab peak RSS GiB | FP32 HNSW numerical payload MiB | HARE R6 codec payload MiB (calculated) |
|---:|---:|---:|---:|---:|
| 100k | 0.898 | 0.532 | 390.63 | 87.74 |
| 250k | 2.132 | 1.315 | 976.56 | 219.35 |
| 500k | 3.791 | 2.618 | 1,953.13 | 438.69 |

The RSS numbers use macOS `time -l` maximum resident bytes. Reported process RSS includes original FP32 inputs retained for the oracle; HARE also builds four diagnostic packed views (136 B/row per view) and uses scratch buffers. HNSW graph allocations are additional to its 4,096 B/row payload. HARE lab R6 codec is 920 B/row, not the 912 B/row reported by the separate managed fixture. None of these peak RSS figures is a standalone index storage measurement.

### Memory state at the 500k checkpoint

After the 500k runs, system swap usage was 7,942.12 MiB of 9,216 MiB allocated. A subsequent idle 15-second `vm_stat` comparison showed 0 additional swapouts, 28 swapins (448 KiB with 16 KiB pages), and 0 additional compressions; `memory_pressure` reported 65% system-wide memory free. This supports low active swapping during that idle observation, not proof that memory pressure was absent during the benchmark. The 500k HARE process reported zero swaps itself.

A restart is planned before the 1M runs to reduce memory-state confounds following the long export and benchmark session. The reset will be noted rather than treated as identical host conditions. Record memory/swap state before and after each run; repeat selected smaller controls if needed to quantify the effect.

## 6. Reproduction and upcoming measurements

The original RC.2 [build and dataset preparation guide](../rc2-msmarco-100k/reproduce.md) applies, but use the verified assembled 1M corpus with its separate preparation and embedding manifests. Confirm both exact commits, model and vector hashes. Keep local outputs in a fresh directory, and don't write benchmark outputs into the release checkout.

```bash
ROOT=/absolute/path/to/CoreQuarry-RC2
DATA=/absolute/path/to/msmarco-1000000
BASE="$DATA/base.fvecs"
QUERY="$DATA/queries.fvecs"
SCALE=/absolute/path/to/new/scaling-results
mkdir -p "$SCALE"

git -C "$ROOT" rev-parse HEAD
git -C "$ROOT/Schmate" rev-parse HEAD
shasum -a 256 "$BASE" "$QUERY"
cd "$ROOT/build/Schmate"

(
  set -e
  set -o pipefail
  for N in 100000 250000 500000; do
    /usr/bin/time -l \
      ./rabitq_scale "$N" 100 10 150 10 l2 fp32 \
      "$BASE" "$QUERY" \
      2>&1 | tee "$SCALE/fp32-hnsw-N${N}.log"

    /usr/bin/time -l \
      ./hare_coarse_lab --neon-e2e "$N" 100 10 200 3 \
      "$BASE" "$QUERY" "$SCALE/hare-neon-N${N}.csv" \
      2>&1 | tee "$SCALE/hare-neon-N${N}.log"
  done
)
```

HARE requires new CSV output paths and runs the full ten-case matrix, not only the selected NEON controls plotted here. Both harnesses read and normalize the requested prefixes, compute their own exhaustive oracle and exclude it from query timing. For the planned 1M run, use N=1000000, keep all other settings unchanged and run the two executables separately. Monitor the 16 GiB host and record `date`, `sysctl vm.swapusage`, `memory_pressure`, and `vm_stat` before and after each. Do not silently change residency, compiler, query or search parameters to accommodate memory pressure.

Next steps:
- Complete the 1M fixed-parameter FP32 and HARE comparison after the restart; no extrapolated 1M measurements are plotted.
- Sweep HNSW efSearch and HARE shortlist C at comparable numerical recall, then repeat Q1000 at selected sizes.
- Add native Q8 HNSW, FP32-reranked Q8 and managed HARE scaling, standalone memory and durable construction measurements, and properly instrumented energy.
- Evaluate relevance against qrels on a genuinely fresh holdout with returned IDs and a shared exact oracle; add uncertainty estimates and interleaved repetitions.

## Data

- [FP32 HNSW measured summaries](fp32-hnsw.csv)
- [HARE selected scalar and NEON timing rows](hare-neon-selected.csv)
- [HARE resource summaries](hare-resources.csv)
- [Dataset provenance](dataset-provenance.json)

Tables and plots derive from the maintainer's January 2 supplied summaries. Missing measurements are blank in the CSVs. The tagged releases and source pins are unchanged; these are documentation-only follow-up observations.
