#!/bin/bash
mkdir -p results/baseline_st

# Absolute path to workspace
WORKSPACE_DIR="$PWD"

benchmarks=(
    "microbenchmarks/mibench/bitcount_riscv"
    "microbenchmarks/mibench/dijkstra_riscv"
    "microbenchmarks/mibench/sha_riscv"
    "microbenchmarks/bzip2_riscv"
)

options=(
    "1125000"
    "${WORKSPACE_DIR}/microbenchmarks/mibench/dijkstra_input.dat"
    "${WORKSPACE_DIR}/microbenchmarks/mibench/sha_input.asc"
    "-z -k -f ${WORKSPACE_DIR}/microbenchmarks/bzip2_input.tar.gz"
)

# List of CPS rates
cps_rates=(1000) # Baseline doesn't depend on CPS, run only once

# Create a commands file for xargs
rm -f commands_to_run_riscv.txt

for i in "${!benchmarks[@]}"; do
    bench="${benchmarks[$i]}"
    opts="${options[$i]}"
    bench_name=$(basename $bench)
    
    cmd="build/RISCV/gem5.opt -d results/baseline_st/${bench_name} configs/cibpu/run_baseline.py \
        --cmd=${bench} \
        --options=\"${opts}\" \
        --cpu-type=DerivO3CPU \
        --bp-type=TAGE_SC_L_8KB \
        --warmup-insts=1000000 \
        --maxinsts=11000000"
    echo "$cmd" >> commands_to_run_riscv.txt
done

# Run up to 4 jobs in parallel
cat commands_to_run_riscv.txt | xargs -d '\n' -I CMD -P 4 bash -c CMD
