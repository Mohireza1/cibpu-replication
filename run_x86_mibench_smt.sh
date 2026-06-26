#!/bin/bash
export LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib:$LD_LIBRARY_PATH

WORKSPACE_DIR="$PWD"

pairs=(
    "microbenchmarks/mibench/bitcount_x86;microbenchmarks/mibench/sha_x86"
    "microbenchmarks/mibench/dijkstra_x86;microbenchmarks/mibench/bitcount_x86"
)

options=(
    "1125000;${WORKSPACE_DIR}/microbenchmarks/mibench/sha_input.asc"
    "${WORKSPACE_DIR}/microbenchmarks/mibench/dijkstra_input.dat;1125000"
)

pair_names=(
    "bitcount_sha"
    "dijkstra_bitcount"
)

rm -f commands_smt.txt

for i in "${!pairs[@]}"; do
    pair="${pairs[$i]}"
    opts="${options[$i]}"
    pname="${pair_names[$i]}"
    
    # Baseline
    echo "env LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib build/X86/gem5.opt -d results/baseline_smt2/${pname} configs/cibpu/run_cibpu_smt.py --cmd=\"${pair}\" --options=\"${opts}\" --smt --bp-type=TAGE_SC_L_8KB --warmup-insts=1000000 --maxinsts=11000000 --cps=3000 > results/baseline_smt2_${pname}.log 2>&1" >> commands_smt.txt
    
    # CIBPU
    echo "env LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib build/X86/gem5.opt -d results/cibpu_smt2/${pname} configs/cibpu/run_cibpu_smt.py --cmd=\"${pair}\" --options=\"${opts}\" --smt --bp-type=CIBPU_BP --warmup-insts=1000000 --maxinsts=11000000 --cps=3000 > results/cibpu_smt2_${pname}.log 2>&1" >> commands_smt.txt
done

cat commands_smt.txt | xargs -d '\n' -I CMD -P 4 bash -c CMD
