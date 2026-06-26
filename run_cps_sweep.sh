#!/bin/bash
export LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib:$LD_LIBRARY_PATH

for cps in 1000 10000; do
    echo "Running Baseline TAGE_SC_L_8KB on large_footprint_riscv at ${cps} CPS..."
    build/RISCV/gem5.opt -d results/baseline_st/large_footprint_riscv_${cps} configs/cibpu/run_baseline.py \
        --cmd=microbenchmarks/large_footprint_riscv \
        --cpu-type=DerivO3CPU \
        --bp-type=TAGE_SC_L_8KB \
        --warmup-insts=1000000 \
        --maxinsts=30000000 \
        --cps=${cps} > results/baseline_st_large_footprint_${cps}.log 2>&1

    echo "Running CIBPU_BP on large_footprint_riscv at ${cps} CPS..."
    build/RISCV/gem5.opt -d results/cibpu_st/large_footprint_riscv_${cps} configs/cibpu/run_cibpu.py \
        --cmd=microbenchmarks/large_footprint_riscv \
        --cpu-type=DerivO3CPU \
        --bp-type=CIBPU_BP \
        --warmup-insts=1000000 \
        --maxinsts=30000000 \
        --cps=${cps} > results/cibpu_st_large_footprint_${cps}.log 2>&1
done

echo "Done!"
