# CoreQuarry RC.2: MS MARCO numerical retrieval on Apple M1 Pro

**Maintainer development benchmark · 1 January 2027 · preliminary, reproducible operating points, not independent acceptance.**

We compare CoreQuarry's two numerical access methods on identical precomputed embeddings: its existing Schmate HNSW implementation (FP32 and signed Q8) and HARE (Hadamard-Accelerated Residual Estimation), including a managed retrieval fixture. This is a systems benchmark, not an official MS MARCO leaderboard submission or a comparison of complete search engines.

## Results in brief

- The fastest measured numerical configuration is **FP32 HNSW: 1.019 ms** mean, 98.8% exact-neighbour recall@10, with a 4,096-byte vector payload.
- HARE R6 with explicit NEON lookup achieves **1.402 ms relaxed / 1.488 ms precise**, both with 98.8% exact-neighbour recall@10. This closely reproduces the December 27 development benchmark.
- Native signed Q8 HNSW at efSearch=150 obtains 94.5% recall at 2.370 ms direct latency. Refining 50 candidates against original FP32 vectors recovers **98.8% at 2.601 ms**. C200/ef200 reaches 99.2% at 3.524 ms.
- Managed HARE with revision-cached visibility averages **1.641 ms**, with verified identical ordered labels across all four managed fixture paths. No independent exact-neighbour recall figure is inferred from that agreement.
- FP32 HNSW is a strong baseline. HARE is designed for graph-independent coarse scanning and compact refinement; it is not claimed to universally replace HNSW.

![Mean and p95 retrieval latency](latency.svg)

## 1. Fixed workload and provenance

| Item | Configuration |
|---|---|
| Source | CoreQuarry [v1.0.0-rc.2](https://github.com/re-Isearch/CoreQuarry/releases/tag/v1.0.0-rc.2), `67325d46c386649508367e6efce027432ad02f7d` |
| Numerical component | Schmate [corequarry-v1.0.0-rc.2](https://github.com/re-Isearch/Schmate/releases/tag/corequarry-v1.0.0-rc.2), `05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8` |
| Other RC.2 gitlinks | bert.cpp `8f631c40680a5bdf6cf195149a6d207fce150315`; ggml `179b60f27b1019d42da01ac532cabdb8f73ba8b7`; ib `be7ac4e70722266b69a281eef3a2cc2b76c8d553` |
| Host | Apple M1 Pro, 16 GB RAM, macOS; external PCIe SSD, case-sensitive APFS (D50) |
| Dataset | Relevance-enriched, deterministic BEIR/MS MARCO passage subset; sampling seed 20261225 |
| Corpus | 100,000 passages, dimension 1,024; 410,000,000-byte little-endian fvecs file including dimension headers |
| Queries | First 1,000 tuning queries; exported file has 2,000 queries (tuning followed by acceptance), 8,200,000 bytes |
| Embedding | BGE-large-en-v1.5 Q8_0 GGUF; normalized float embeddings; empty passage prefix; query prefix `Represent this sentence for searching relevant passages: ` (trailing space) |
| Distance | Squared L2 on normalized vectors; k=10 |
| Execution | Serial queries; no embedding inference included |

The sampler retains eligible relevant passages and fills the remainder with deterministically sampled distractors. Official test IDs are reserved. These observations are on the tuning prefix; the earlier acceptance partition was already inspected during development and is not fresh validation. No holdout claim is made. The operator verified all benchmark dataset checksums before this run. [Input hashes](input-sha256.csv) identify the exact exported vectors and key preparation artifacts. The full local preparation and embedding manifests, compiler/build logs, per-query traces and machine configuration (macOS version, power/thermal conditions) have not been independently archived with this document.

The Q8_0 model weight format is separate from index representation. All methods use the same normalized float embeddings; Q8 HNSW specifically encodes each component as signed fixed point, `clamp(round(x * 127), -127, 127)`, using INT8/NONE/PASS. It is not one-bit RaBitQ, and is not a flat Q8 scan.

## 2. Latency and retrieval fidelity

| Method | efSearch | C | Exact recall@10 | Mean ms | P95 ms | Serial QPS |
|---|---:|---:|---:|---:|---:|---:|
| FP32 HNSW | 150 | — | 98.8% | 1.019 | 1.261 | 981.4 |
| HARE NEON relaxed | — | 200 | 98.8% | 1.402 | 1.480 | 713.3 |
| HARE NEON precise | — | 200 | 98.8% | 1.488 | 1.571 | 672.2 |
| HARE managed numeric | — | 200 | — | 1.575 | 1.634 | 634.8 |
| HARE pinned public | — | 200 | — | 1.590 | 1.640 | 628.8 |
| HARE managed cached | — | 200 | — | 1.641 | 1.696 | 609.5 |
| Q8 HNSW direct C10 | 150 | 10 | 94.5% | 2.370 | 2.970 | 422.0 |
| Q8 HNSW + FP32 C50 | 150 | 50 | 98.8% | 2.601 | 3.229 | 384.5 |
| HARE managed uncached | — | 200 | — | 2.816 | 2.981 | 355.2 |
| Q8 HNSW + FP32 C200 | 200 | 200 | 99.2% | 3.524 | 4.460 | 283.7 |

C denotes candidate depth in the corresponding benchmark. HNSW uses M=16, efConstruction=200, and effective search breadth at least max(efSearch,C). C10 Q8 reports the interval ending at the sorted graph result before FP32 rerank; its original harness also measured 2.407 ms end-to-end including redundant C10 refinement/bookkeeping. C50 and C200 report end-to-end refinement-inclusive time. The FP32 HNSW line is the previously reported RC.2 reference at efSearch=150 (raw log not included here; confirm the original C10 configuration and timing scope against the local archive). The other values come from the maintainer's January 1 supplied summaries/CSV. QPS is reciprocal mean latency, not a concurrent load test.

![Exact-neighbour recall and latency](recall-latency.svg)

**What recall means.** Both RC.2 numerical harnesses compute the fraction of the exhaustive normalized-L2 top 10 recovered, averaged over queries. HARE's oracle uses double-precision accumulated squared distances and keeps them as double; HNSW accumulates in double and stores a float distance before ranking. Near ties may differ. HARE's `oracle_ceiling` measures how many oracle positions are present in the coarse shortlist, while `refined_overlap` measures agreement with the checked FP64 HARE control, not exact-oracle recall. Its QU8 rows have 99.92% shortlist coverage, 98.8% final oracle recall, and 99.99% overlap with that control. A single shared oracle and common returned IDs would make the comparison stricter.

This recall is numerical neighbour fidelity, **not** MS MARCO relevance recall, nDCG or MRR. The latter must be computed against the qrels and clearly identified as sampled-corpus metrics.

**Timing scopes.** HARE lab performs a warm preflight and three randomized repetitions per query (3,000 timings per configuration), including query encoding, lookup table construction, full coarse scan, selection and residual refinement. Packing, corpus encoding, exhaustive oracle, model inference and post-timing verifications are excluded. The HNSW harness builds once per configuration, warms three queries and times one pass over 1,000 queries; original vectors are retained for the oracle and rerank, which also includes result bookkeeping. Managed HARE uses precise QU8/T16, seven segments (16,384 rows each), locked coarse residency, three repetitions and 20 warmup queries per path. It reads synthetic 128-byte source chunks, not live IB documents; no concurrent writers or model inference. Differences in warmups, repetition counts, timing boundaries, cache and allocation state mean the comparison is informative but not fully controlled.

## 3. December 27 versus RC.2

The same-data December 27 development results are recorded in the pinned [chronological HARE research log](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/docs/HARE-research.md).

| NEON policy | Dec 27 mean ms | Jan 1 mean ms | Dec 27 pooled p95 ms | Jan 1 pooled p95 ms | Recall both |
|---|---:|---:|---:|---:|---:|
| Relaxed | 1.405025 | 1.401902 | 1.479208 | 1.480334 | 98.8% |
| Precise | 1.489627 | 1.487712 | 1.574458 | 1.571292 | 98.8% |

Mean differences are under 0.3%; this supports stability of the observed development results, not a statistically established improvement or independent replication. The January run used the separate D50 external volume. Two native HARE audits and checksum verification were reported successful before the run.

For a **matched same-run kernel comparison**, the January relaxed scalar QU8/T16 loop takes 6.237 ms end-to-end (scan 5.823 ms), the NEON form 1.402 ms (scan 0.990 ms): about 4.45x end-to-end and 5.88x scan speedup with the same arithmetic policy, table quantization, layout and residual refinement. All ten HARE cases have 98.8% aggregate oracle recall. This is stronger evidence for the effect of explicit NEON than comparisons across different algorithms with differing timing scopes. [Full ten-case CSV](hare-neon-100k.csv).

## 4. Q8 HNSW: the refinement trade-off

At ef150, increasing the output shortlist from C10 to C50 and refining against the original FP32 vectors recovers 430 additional exact top-10 positions over 1,000 queries; mean time increases from 2.370 ms direct to 2.601 ms end-to-end. At ef200/C200, recall becomes 99.2%. Relative to C200, C50 reduces mean latency by 26.2% and raises reciprocal-mean throughput by 35.5%, for 0.4 percentage points less recall.

At C50, mean query encoding is 2.011 µs, graph search plus heap handling is 2,500.826 µs, and refinement/bookkeeping is 98.198 µs. Over 96% of the measured mean is in search/heap. The Q8 builds at 100k took 355.640, 360.233 and 354.913 seconds (separate builds); the prior FP32 reference build took 138.537 seconds. The observation motivates profiling signed INT8 distance arithmetic and graph traversal/heap processing, not a conclusion that any one kernel is proven responsible.

## 5. What the storage figures mean

![Per-vector payload and auxiliary storage](payload.svg)

| Representation | Vector/codec bytes per row | Additional reported bytes | Base payload, 100k |
|---|---:|---:|---:|
| FP32 HNSW | 4,096 | HNSW graph not included | 390.63 MiB |
| Q8 HNSW | 1,024 | HNSW graph not included | 97.66 MiB |
| Q8 + FP32 refinement | 1,024 | 4,096 original-vector bytes, plus graph | 97.66 MiB + 390.63 MiB |
| HARE R6 lab | 920 | 136 B/row additional T16 diagnostic execution view | 87.74 MiB |
| HARE R6 managed | 912 | 44 B/row serialized metadata in this fixture | 86.98 MiB |

HARE lab's original codec and managed fixture's packed payload are different accounting scopes; do not substitute 912 B for the lab's 920 B. Managed fixture reported 91,200,000 payload bytes and 4,400,000 serialized metadata bytes; its source text/OBN, storage/mapping overhead and other runtime allocations are not represented by those two totals. FP32 refinement vectors may be stored separately but must be accessible. HNSW graph, allocator, mappings, query buffers, lab diagnostic views and source files are not included in the base column.

Mac `time -l` maximum RSS for Q8 C10/C50/C200 was 548,814,848 / 633,044,992 / 656,474,112 bytes (523.4 / 603.7 / 626.1 MiB). The benchmark retains the full FP32 input for truth/rerank, so RSS is **not** standalone compressed index memory. The managed fixture build took 1.724 s; this encodes and writes a different structure and is not a matched HNSW graph-construction benchmark. CPU cycle/instruction counters cover whole processes including the exhaustive oracle and construction; they are not energy per query.

## 6. Managed retrieval

| Path | Mean ms | P95 ms | P99 ms | Serial QPS |
|---|---:|---:|---:|---:|
| Numeric (pinned maps) | 1.575332 | 1.634417 | 1.699416 | 634.8 |
| Pinned public | 1.590411 | 1.639792 | 1.711334 | 628.8 |
| Managed cached | 1.640756 | 1.695750 | 1.767584 | 609.5 |
| Managed uncached | 2.815502 | 2.981125 | 3.147416 | 355.2 |

All paths returned identical ordered labels; public source metadata and text were verified. Each cached repetition performed one full visibility capture, whereas uncached performed 1,021 (admission, 20 warmups, 1,000 queries). This quantifies why stable-revision visibility reuse matters. See the [managed benchmark protocol](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/docs/HARE-managed-benchmark.md).

## 7. Why 100k? Scaling and external context

100k is a practical development point: 1,024D FP32 corpus data occupies 390.63 MiB, the exact oracle is tractable (about 90 seconds per 1,000-query HNSW run), and we can repeat experiments on local hardware with frozen data. It is a useful stress point, not a claim that the full MS MARCO corpus fits the same latency or quality envelope.

A Q8 smoke test at 10k passages and 100 queries gave 1.843 ms mean, 2.259 ms p95, 95.8% recall, and 23.302 s build time (ef150/C10). At 100k and 1,000 queries it gave 2.370 ms, 2.970 ms, 94.5% and 355.640 s. Mean query latency increased 28.6% for a tenfold increase in corpus size; construction grew 15.26x. Because both corpus and query prefixes changed, this is only an indicative scaling observation. HARE's coarse scan scores every vector, so its work grows with N at fixed dimension, but cache, memory bandwidth, shortlist selection and implementation details affect measured scaling. No crossover size is inferred. A controlled 10k/50k/100k/250k/500k/1M sweep with a fixed query set, fresh verified data for larger sizes, and matched quality is needed.

The earlier CoreQuarry [Briefing](../../CoreQuarryBriefing.pdf) and [repository README](../../../README.md#why-it-works-this-way) describe older HNSW/FAISS tests (768 dimensions, including a million-vector single-thread comparison). Those workloads and configurations differ from this 1,024D experiment. The older evidence is a reason to take HNSW seriously, not to splice historical QPS into this chart.

For a closer historical external comparison, the [December HARE research note, Section 5.1](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/docs/HARE-research-note.md#51-external-reference-faiss-rabitq-fastscan) records a strict CPU-only Faiss 1.16.1 run on the same M1 Pro and enriched 100k development data: FastScan6 2.881 ms/98.85%, FastScan7 2.698 ms/99.29%, FastScan8 2.658 ms/99.50%. These are separate-run Python-binding versus native C++ timings predating RC.2, not a new FAISS benchmark or universal superiority claim. The note contains all seven tested FAISS configurations and explains their memory accounting and differences.

## 8. Reproduce the experiment

See [reproduction commands](reproduce.md), [input hashes](input-sha256.csv), and machine-readable data:

- [consolidated operating points](results.csv);
- [HARE native kernel matrix](hare-neon-100k.csv);
- [Q8 HNSW runs, including 10k smoke](q8-hnsw.csv);
- [HARE managed summaries](hare-managed.csv).

The HARE CSV is transcribed from the complete supplied lab output. Other CSVs consolidate supplied summaries; the original logs and per-query arrays are not supplied with this document. The Q8 adapter is a local benchmark-only modification of the pinned RC.2 harness, not a change to the tagged product. The adapter does not replace the actual INT8 storage or distance implementation.

## 9. Next steps and limitations

- Archive complete operator logs, build/compiler flags, host/OS and power state, preparation manifests, dataset hashes, and per-query IDs/timing output.
- Repeat selected operating points, interleave comparable runs, and build HNSW once per configuration to sweep efSearch/C without repeated construction confounds.
- Use one shared exhaustive oracle and measure nDCG@10, MRR@10 and relevance recall on a truly fresh held-out partition; release only the allowable reproducibility artifacts.
- Measure standalone index bytes, mapped/resident memory and cold/warm access separately from the benchmark process that retains oracle inputs.
- Run a controlled scale sweep beyond 100k and report energy per query with idle power and instrumentation protocol, rather than deriving energy from CPU cycle counts.
- Profile Q8 traversal and distance arithmetic before changing signed INT8 SIMD code; preserve the tested RC.2 reference and regression semantics.

These measurements are evidence of useful trade-offs on one local workload, not a state-of-the-art or full-corpus claim. Independent reproductions and contrary results are welcome.
