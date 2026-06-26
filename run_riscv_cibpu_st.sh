#!/bin/bash
export LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib:$LD_LIBRARY_PATH
mkdir -p results/cibpu_st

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

cps_rates=(1000 3000 10000)

rm -f commands_to_run_cibpu_riscv.txt

for i in "${!benchmarks[@]}"; do
    bench="${benchmarks[$i]}"
    opts="${options[$i]}"
    bench_name=$(basename $bench)
    
    for cps in "${cps_rates[@]}"; do
        cmd="env LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib build/RISCV/gem5.opt -d results/cibpu_st/${bench_name}_${cps} configs/cibpu/run_cibpu.py \
            --cmd=${bench} \
            --options=\"${opts}\" \
            --cpu-type=DerivO3CPU \
            --bp-type=CIBPU_BP \
            --warmup-insts=1000000 \
            --maxinsts=11000000 \
            --cps=${cps}"
        echo "$cmd" >> commands_to_run_cibpu_riscv.txt
    done
done

# Run up to 4 jobs in parallel
cat commands_to_run_cibpu_riscv.txt | xargs -d '\n' -I CMD -P 4 bash -c CMD
