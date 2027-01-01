#!/usr/bin/env python3
"""Recreate the local RC.2 benchmark-only Q8 adapter (no tracked-source edits)."""
import argparse
import subprocess
from pathlib import Path

PIN = "05f5a1c2cedba962dc0e98d6b6ac20f21059d8e8"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("schmate", type=Path, help="RC.2 Schmate checkout")
parser.add_argument("output", type=Path, help="separate output directory")
args = parser.parse_args()
head = subprocess.check_output(
    ["git", "-C", str(args.schmate), "rev-parse", "HEAD"], text=True
).strip()
if head != PIN:
    raise SystemExit(f"Expected {PIN}; found {head}")
source = subprocess.check_output(
    ["git", "-C", str(args.schmate), "show", "HEAD:tests/rabitq_scale.cpp"],
    text=True
)

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise SystemExit(f"Unexpected source: {old}")
    source = source.replace(old, new, 1)

replace("std::make_unique<hnswlib::SpaceRaBitQ>(dim, cfg.ip)", "std::make_unique<hnswlib::SpaceQuantized<float>>(\n                dim,\n                hnswlib::StorageType::INT8,\n                hnswlib::QuantMode::NONE,\n                hnswlib::OptBinMode::PASS)")
source = source.replace("rabitq", "q8")

replace("const Options cfg = parse(argc, argv);", "const Options cfg = parse(argc, argv);\n        if (cfg.ip || cfg.diagnose)\n            throw std::invalid_argument(\n                \"Use L2 without --diagnose in this benchmark\");")

replace("std::vector<double> total_us;", "std::vector<double> total_us, direct_us;")

replace("total_us.push_back(elapsed_us(t0, t3));", "total_us.push_back(elapsed_us(t0, t3));\n            direct_us.push_back(elapsed_us(t0, t2));")

replace("std::sort(total_us.begin(), total_us.end());", "std::sort(total_us.begin(), total_us.end());\n        std::sort(direct_us.begin(), direct_us.end());\n\n        const double direct_mean_us =\n            (sum_encode_us + sum_search_us) / nq;\n\n        std::cout << \"Direct mean ms=\"\n                  << direct_mean_us / 1000\n                  << \" direct p95 ms=\"\n                  << direct_us[std::min(direct_us.size() - 1,\n                        direct_us.size() * 95 / 100)] / 1000\n                  << \" direct QPS=\"\n                  << 1e6 / direct_mean_us\n                  << std::endl;")

args.output.mkdir(parents=True, exist_ok=True)
target = args.output / "q8_hnsw_scale.cpp"
target.write_text(source)
print(target)
