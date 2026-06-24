#!/bin/bash
set -e

# Create target directory
mkdir -p microbenchmarks/mibench

CC="riscv64-linux-gnu-gcc"
CFLAGS="-static -O3"

echo "Building bitcount..."
cd ../mibench/automotive/bitcount
$CC $CFLAGS bitcnt_1.c bitcnt_2.c bitcnt_3.c bitcnt_4.c bitcnts.c bitfiles.c bitstrng.c bstr_i.c -o bitcount_riscv
cp bitcount_riscv ../../../gem5/microbenchmarks/mibench/
cd ../../../gem5

echo "Building dijkstra..."
cd ../mibench/network/dijkstra
$CC $CFLAGS dijkstra_small.c -o dijkstra_riscv
cp input.dat ../../../gem5/microbenchmarks/mibench/dijkstra_input.dat
cp dijkstra_riscv ../../../gem5/microbenchmarks/mibench/
cd ../../../gem5

echo "Building stringsearch..."
cd ../mibench/office/stringsearch
$CC $CFLAGS pbmsrch_small.c bmhasrch.c bmhisrch.c bmhsrch.c -o stringsearch_riscv
cp stringsearch_riscv ../../../gem5/microbenchmarks/mibench/
cd ../../../gem5

echo "Building sha..."
cd ../mibench/security/sha
$CC $CFLAGS sha.c sha_driver.c -o sha_riscv -DLITTLE_ENDIAN
cp input_small.asc ../../../gem5/microbenchmarks/mibench/sha_input.asc
cp sha_riscv ../../../gem5/microbenchmarks/mibench/
cd ../../../gem5

echo "MiBench RISC-V build complete!"
