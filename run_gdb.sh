#!/bin/bash
env LD_LIBRARY_PATH=/home/mohireza/miniconda3/lib gdb -batch -ex "run" -ex "bt" --args build/RISCV/gem5.opt -d results/cibpu_st/bitcount_riscv_1000 configs/cibpu/run_cibpu.py --cmd=microbenchmarks/mibench/bitcount_riscv --options="1125000" --cpu-type=DerivO3CPU --bp-type=CIBPU_BP --warmup-insts=1000000 --maxinsts=11000000 --cps=1000
