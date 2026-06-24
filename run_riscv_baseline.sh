#!/bin/bash
mkdir -p results/baseline_st

# Absolute path to workspace
WORKSPACE_DIR="$PWD"

# We will test bzip2 for a long running simulation
benchmarks=("bzip2_riscv")
options=("-z -k -f ${WORKSPACE_DIR}/microbenchmarks/bzip2_input.tar.gz")

# List of CPS rates
cps_rates=(1000 3000 10000)

# Create a commands file for xargs
rm -f commands_to_run_riscv.txt

for i in "${!benchmarks[@]}"; do
    bench="${benchmarks[$i]}"
    opts="${options[$i]}"
    for cps in "${cps_rates[@]}"; do
        cmd="build/RISCV/gem5.opt -d results/baseline_st/${bench}_${cps} configs/cibpu/run_baseline.py \
            --cmd=microbenchmarks/${bench} \
            --options=\"${opts}\" \
            --cpu-type=DerivO3CPU \
            --bp-type=TAGE_SC_L_64KB \
            --warmup-insts=1000000 \
            --maxinsts=100000000 \
            --cps=${cps}"
        echo "$cmd" >> commands_to_run_riscv.txt
    done
done

# Run up to 3 jobs in parallel
cat commands_to_run_riscv.txt | xargs -I CMD -P 3 bash -c CMD
