# Reproduction commands

These commands target the immutable CoreQuarry RC.2 checkout. This report and its helper files were added to main after RC.2; copy/download the two Q8 helper files from this documentation directory into a separate work area rather than expecting them in the tag.

## Checkout and build

```bash
git clone --recurse-submodules --branch v1.0.0-rc.2 \
  https://github.com/re-Isearch/CoreQuarry.git CoreQuarry-RC2
cd CoreQuarry-RC2
git rev-parse HEAD
git submodule status
git -C Schmate rev-parse HEAD

# For a fresh native Release build; preserve an existing verified build's flags.
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DSCHMATE_BUILD_ENERGY_TESTS=ON -DSCHMATE_ENABLE_HARE_READER=ON
cmake --build build -j 8 --target hare_coarse_lab hare_managed_bench \
  rabitq_scale schmate_fvecs

ROOT="$PWD"
SRC="$ROOT/Schmate"
BUILD="$ROOT/build"
BENCH="$BUILD/Schmate"
DATA=/absolute/path/to/verified/msmarco-100k
OUT=/absolute/path/to/new/results
mkdir -p "$OUT"
BASE="$DATA/base.fvecs"
QUERY="$DATA/queries.fvecs"
```

Record the exact macOS version, host configuration, compiler, CMake cache/build flags, mount point, temperature/power policy and hashes alongside results. Maintain the RC.2 submodule pins in the report. The native ARM build and the exact local flags from January 1 are distinct from these generic fresh-build instructions.

## Dataset

Reuse the verified exported vectors if available. Compare the hashes in [input-sha256.csv](input-sha256.csv), e.g.:

```bash
shasum -a 256 "$BASE" "$QUERY"
wc -c "$BASE" "$QUERY"
```

If regenerating, obtain the BEIR MS MARCO source in the format expected by the pinned preparation tool and a legitimate copy of the BGE-large-en-v1.5 Q8_0 GGUF model. Verify the model hash. The sampler uses the seed and partition sizes recorded below; a different upstream dataset version or floating-point exporter build may produce different hashes. Never label regenerated vectors identical unless the checksums match.

```bash
python3 "$SRC/tools/prepare_msmarco.py" \
  --source /absolute/path/to/beir/msmarco \
  --out /absolute/path/to/msmarco-100k-text \
  --n 100000 --tuning 1000 --acceptance 1000 --seed 20261225

python3 "$SRC/tools/embed_msmarco.py" \
  --prepared /absolute/path/to/msmarco-100k-text \
  --model /absolute/path/to/bge-large-en-v1.5-q8_0.gguf \
  --exporter "$BENCH/schmate_fvecs" \
  --out /absolute/path/to/new/msmarco-100k \
  --dimension 1024 --base-prefix '' \
  --query-prefix 'Represent this sentence for searching relevant passages: '
```

See the pinned [export documentation](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/docs/Fvecs_Export.md). The first 1,000 exported queries are the tuning prefix; the second 1,000 are not used in this experiment. Keep official reserved test IDs out of tuning and use a genuinely fresh partition for future acceptance.

## HARE native and managed

```bash
cd "$BENCH"
./hare_coarse_lab --audit-neon
./hare_coarse_lab --self-test
./hare_coarse_lab --neon-e2e 100000 1000 10 200 3 \
  "$BASE" "$QUERY" "$OUT/hare-neon-100k.csv" \
  2> "$OUT/hare-neon-100k.log"

./hare_managed_bench 100000 1000 10 200 3 \
  "$BASE" "$QUERY" --segment-rows 16384 \
  > "$OUT/hare-managed-100k.log" 2>&1
```

Use a new HARE CSV path. The default managed coarse-page locking must succeed; do not silently switch to pageable residency. Add `--samples` to a separate run for raw timings. See [managed benchmark documentation](https://github.com/re-Isearch/Schmate/blob/05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8/docs/HARE-managed-benchmark.md).

## FP32 HNSW control

Use the stock RC.2 `rabitq_scale` benchmark in FP32 mode, not the experimental RaBitQ mode. This is the intended repeat of the ef150/C10 control; confirm the original C setting and timing scope from the archived FP32 log before making a strict historical replication claim.

```bash
/usr/bin/time -l "$BENCH/rabitq_scale" \
  100000 1000 10 150 10 l2 fp32 "$BASE" "$QUERY" \
  2>&1 | tee "$OUT/fp32-hnsw-ef150.log"
```

The stock harness includes minimal FP32 rerank and bookkeeping even for C10. For direct-only timing with the same instrumentation as Q8, use the generated adapter in `fp32` mode (repeat this control rather than retroactively relabeling the older result).

## Native Q8 HNSW adapter

The stock RC.2 driver has no Q8 CLI mode. The local adapter selects Schmate's actual signed INT8 PASS space and records direct latency before FP32 refinement. The source generator checks the pinned commit and exact source anchors. No tracked product source changes are necessary.

Set `REPORT` to an absolute path to this post-RC.2 documentation directory, or to a separate directory containing the downloaded [prepare-q8.py](prepare-q8.py) and [q8-benchmark.cmake](q8-benchmark.cmake).

```bash
REPORT=/absolute/path/to/downloaded/helpers
LAB="$OUT/q8-hnsw"
python3 "$REPORT/prepare-q8.py" "$SRC" "$LAB"
cp "$REPORT/q8-benchmark.cmake" "$LAB/"

# Use the fresh RC.2 build above (or its existing CMake cache).
# Do not overwrite another project include hook.
cmake -S "$ROOT" -B "$BUILD" \
  -DCMAKE_PROJECT_sbert_search_INCLUDE="$LAB/q8-benchmark.cmake"
cmake --build "$BUILD" --target q8_hnsw_scale -j 8
BIN="$LAB/q8_hnsw_scale"

"$BIN" 10000 100 10 150 10 l2 q8 "$BASE" "$QUERY" \
  2>&1 | tee "$LAB/q8-smoke.log"

# Confirm mode=q8 and Payload B/vec=1024, then run all three 100k points.
for CONFIG in '150 10' '150 50' '200 200'; do
  EF=${CONFIG% *}
  C=${CONFIG#* }
  /usr/bin/time -l "$BIN" 100000 1000 10 "$EF" "$C" l2 q8 \
    "$BASE" "$QUERY" 2>&1 | tee "$LAB/q8-ef${EF}-c${C}.log"
done

# Remove the build-only hook after measurements.
cmake -S "$ROOT" -B "$BUILD" -U CMAKE_PROJECT_sbert_search_INCLUDE
git -C "$ROOT" status --short
git -C "$SRC" status --short
```

The adapter generator uses the same successful substitutions used for the January 1 benchmark. Its exact source anchors were checked against the pinned source, but this packaged copy has not been newly compiled on macOS. Run each stage in order and stop on a build or benchmark failure (pipelines using tee may mask a failing benchmark unless pipefail is enabled). Preserve original output and do not overwrite the baseline. The measured Q8 process includes the exact oracle and original FP32 data, not a production-only resident footprint. A future benchmark should build once, sweep search settings, emit returned IDs, separate RSS by stage, and use a shared oracle.
