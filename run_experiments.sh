#!/bin/bash

# Create an array of benchmarks
benchmarks=(
    "tests/microbenchmarks/quicksort_x86"
    "tests/microbenchmarks/control_flow_x86"
    "tests/microbenchmarks/prime_sieve_x86"
    "tests/microbenchmarks/matrix_multiply_x86"
    "tests/microbenchmarks/binary_search_x86"
)

# Create an array of CPS rates
cps_rates=(1000 3000 10000)

# File to store commands
cmd_file="commands_to_run.txt"
rm -f $cmd_file

# Generate all 15 commands
for bench in "${benchmarks[@]}"; do
    bench_name=$(basename $bench)
    for cps in "${cps_rates[@]}"; do
        outdir="results/baseline_st/${bench_name}_${cps}"
        mkdir -p "$outdir"
        echo "build/X86/gem5.opt -d $outdir configs/cibpu/run_baseline.py --cmd=$bench --cpu-type=DerivO3CPU --bp-type=TAGE_SC_L_64KB --warmup-insts=1000 --maxinsts=11000 --cps=$cps > $outdir/sim.log 2>&1" >> $cmd_file
    done
done

# Run them in parallel using xargs (use up to 15 parallel processes)
echo "Running $(wc -l < $cmd_file) simulations in parallel to make it much faster..."
cat $cmd_file | xargs -I {} -P 15 bash -c '{}'
echo "All simulations completed."
