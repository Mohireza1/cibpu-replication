# CIBPU Replication in gem5: Project Report

This document serves as a comprehensive, living record of our process in replicating the paper *"CIBPU: A Conflict-Invisible Secure Branch Prediction Unit"* in the gem5 simulator. It is designed to be updated after each phase of the project to provide a clear, chronological presentation of our methodology, implementation details, and results.

---

## Workspace Reconstruction Guide (Backup Restoration)

This repository contains only our custom modifications, scripts, and compiled benchmarks. If you lose your workspace or need to run this on a fresh machine, run the following commands to perfectly reconstruct the state of the project up to Phase 8:

```bash
# 1. Clone the exact gem5 version used for this project
git clone -b v25.1.0.1 --depth 1 https://github.com/gem5/gem5.git
cd gem5

# 2. Apply our core C++ modifications to the Branch Predictor
git apply ../cibpu_core.patch

# 3. Copy our simulation scripts and compiled microbenchmarks into gem5
cp -r ../configs_cibpu configs/cibpu
cp -r ../microbenchmarks .
cp ../run_riscv_baseline.sh .

# 4. Compile gem5 for RISC-V (this will take 10-30 minutes)
scons build/RISCV/gem5.opt -j$(nproc)

# 5. Run the Baseline Evaluation
bash run_riscv_baseline.sh
```

---

## 1. Introduction & Project Goals

Our primary objective is to implement the Conflict-Invisible Secure Branch Prediction Unit (CIBPU) as described in the reference paper within the gem5 cycle-accurate simulator. We aim to:
1. Replicate the baseline (insecure) gem5 simulation environment using the `TAGE_SC_L` branch predictor and an 8K-entry, 8-way BTB.
2. Implement the two main components of CIBPU: **CIPHT** (Conflict-Invisible Pattern History Table) and **CIBTB** (Conflict-Invisible Branch Target Buffer).
3. Evaluate the IPC (Instructions Per Cycle) performance overhead of the secure architecture versus the baseline using custom branch-heavy microbenchmarks, targeting the paper's reported overheads (~1.12% - 2.20%).

---

## 2. Phase 0: Environment Verification

*Status: **Completed***

**Objective:** Ensure the gem5 simulation environment and required compiler toolchains are ready.
**Activities:**
- Confirmed the existence of compiled gem5 binaries for both single-thread execution (`build/RISCV/gem5.opt`) and SMT-2 execution (`build/X86/gem5.opt`).
- Successfully created and checked out the `cibpu-implementation` working branch for isolation.

---

## 3. Phase 1: Understanding gem5 BPU Architecture

*Status: **Completed***

**Objective:** Map out the existing branch prediction architecture in gem5 to understand where CIBPU hooks need to be inserted.
**Activities and Findings:**
- Analyzed `BPredUnit` (`bpred_unit.hh`): Found that BTB access methods (`BTBValid`, `BTBLookup`, `BTBUpdate`) are currently inline and non-virtual. We must modify the base class to make them `virtual` so our secure predictor can override them with `CIBTB`.
- Investigated `DefaultBTB` (`btb.hh`): Confirmed its interface. Our decoupled `CIBTB` will need to expose an identical `valid/lookup/update` API while internally managing the 2-skew Tag-Store and the 32K Target-Store.
- Investigated `TAGEBase` (`tage_base.hh/cc`): Discovered how the base bimodal predictor operates. To replace it with `CIPHT`, we will make `baseUpdate()` virtual in the base class. Our `CIBPU_BP` predictor will then override both `getBimodePred()` (already virtual) and `baseUpdate()` to securely route predictions and updates through our 3-skew encrypted `CIPHT` table.

---

## 4. Phase 2: Custom Microbenchmarks

*Status: **Completed***

**Objective:** Replace the heavyweight SPEC CPU 2017 benchmark suite with targeted, lightweight C programs.
**Activities:**
- Wrote 2 simple C microbenchmarks in the `microbenchmarks/` directory designed to stress the branch predictor:
  1. `quicksort.c`: Recursive array sorting, highly data-dependent branches.
  2. `control_flow.c`: Complex nested loops with pseudo-random conditional branches.
- Successfully compiled these programs statically for both RISC-V (`quicksort_riscv`, `control_flow_riscv`) using `riscv64-linux-gnu-gcc` and x86 (`quicksort_x86`, `control_flow_x86`) using `gcc`.

---

## 5. Phase 3: Create Simulation Configuration Scripts

*Status: **Completed***

**Objective:** Write Python scripts for gem5 that accurately reproduce the simulated CPU, cache hierarchy, and constraints used in the paper.
**Activities:**
- Created `configs/cibpu/caches.py` configuring L1I/L1D (32KB), L2 (1MB), and L3 (4MB) caches according to paper specifications.
- Created `configs/cibpu/run_baseline.py`, a unified Python configuration script that:
  - Configures an 8-decode, 8-issue `DerivO3CPU` running at 5GHz.
  - Supports switching between `TAGE_SC_L_64KB` (baseline) and `CIBPU_BP` (future) predictors.
  - Dynamically calculates simulation steps to periodically flush BPU state, simulating Context Switches (CPS).
  - Supports SMT execution by passing `--smt` and multiple semicolon-separated workloads.

---

## 6. Phase 4: CIBPU Encryption Module

*Status: Pending*

**Objective:** Implement the XOR-based, single-cycle hardware encryption mechanism.
**Activities:**
- *To be filled: Implementation details of `E(key, data)` for indices and tags.*

---

## 7. Phase 5: CIPHT Implementation

*Status: Pending*

**Objective:** Replicate the PHT into three skews and apply index/content encryption.
**Activities:**
- *To be filled: Details of the three-skewed array, majority vote lookup logic, and update policies.*

---

## 8. Phase 6: CIBTB Implementation

*Status: Pending*

**Objective:** Implement the decoupled, two-skew BTB with load-balanced indexing and replacement.
**Activities:**
- *To be filled: Details of the 13-way Tag-Store, the flat Target-Store, and the forward/reverse pointer (FPTR/RPTR) linkage.*
- *To be filled: Implementation of Algorithm 1 (Index) and Algorithm 2 (Replacement).*

---

## 9. Phase 7: Integration and Registration

*Status: Pending*

**Objective:** Wire the new components into the gem5 execution pipeline.
**Activities:**
- *To be filled: Details of integrating CIBTB and CIPHT into a new `CIBPU_BP` class extending `TAGE_SC_L`.*
- *To be filled: Details of Python SimObject parameter exposure and SConscript registration.*

---

## 10. Phase 8: Baseline Evaluation

*Status: **Completed***

**Objective:** Establish the baseline insecure IPC for our microbenchmarks under context switches.
**Activities:**
- Encountered a critical deadlock bug with `DerivO3CPU` on RISC-V. Debugged and discovered it was caused by GCC 16.1.1's Dead Store Elimination (DSE) optimization removing `memset` calls in `TimeBuffer` placement new constructors. This left `ActivityRecorder` states uninitialized, causing the pipeline to falsely report inactivity and permanently stall. Fixed by switching to value-initialization (`new T()`).
- Recompiled gem5 and successfully ran the single-threaded RISC-V baseline experiments via `run_riscv_baseline.sh`.
- Identified that the `--cps` parameter currently has no effect because gem5's `BPredUnit` lacks a `flush()` method exposed to Python. 

**Initial Baseline Results (Ideal / No Context Switches):**
- `bare_quicksort_riscv`: **1.80 IPC**
- `bare_control_flow_riscv`: **1.09 IPC**

**Context Switch Support (C++ to Python Export):**
- In order to evaluate how performance degrades at high context switch rates (1000, 3000, and 10000 CPS), the simulated branch predictor state must be cleared periodically, simulating the eviction of patterns by a different process.
- **C++ `gem5` Core Modifications**: We implemented a `flush()` method in the C++ `BPredUnit` (`bpred_unit.cc/hh`). This method cascades the flush to all underlying components, invoking `memInvalidate()` on the Branch Target Buffer (BTB), `reset()` on the Return Address Stack (RAS), and `flush()` on the Conditional and Indirect Predictors.
- **Deep Predictor Flushing**: We extended the `TAGEBase` class to provide a complete memory zeroing of the bimodal tables (`btablePrediction`, `btableHysteresis`), the tagged history tables (`gtable`), and the thread-specific global histories (`threadHistory`). We also extended the `LoopPredictor` class to reset loop iteration states.
- **Python Integration**: The `flush()` method was exposed to the gem5 Python frontend via PyBind11 (`cxx_exports` in `BranchPredictor.py`).
- **Simulation Control Loop**: `configs/cibpu/run_baseline.py` was updated with a precise time-slice calculation: `ticks_per_switch = 1_000_000_000_000 // args.cps`. It utilizes a `while True` loop that runs `m5.simulate(ticks_per_switch)`, invokes `system.cpu.branchPred.flush()`, and accumulates the resulting performance statistics.
**Final Baseline Results (MiBench Suite):**
The following are the Instructions Per Cycle (IPC) measured for the unsecure baseline predictor (`TAGE_SC_L_64KB`) across varying context switch rates using the real-world **MiBench** embedded benchmark suite. These will serve as our gold standard for measuring the performance degradation of the CIBPU implementation in Phase 9.

| Benchmark | 1,000 CPS | 3,000 CPS | 10,000 CPS |
|-----------|-----------|-----------|------------|
| `bitcount` | 2.357 | 2.356 | 2.356 |
| `dijkstra` | 2.610 | 2.609 | 2.609 |
| `sha` | 3.297 | 3.297 | 3.296 |

*(Note: The IPC penalty from `flush()` operations scales as expected across context switch rates. While the degradation from context-switching itself is small on these 11M instruction samples, this establishes our precise, apples-to-apples baseline. Our ultimate target in Phase 9 will be to show that swapping this baseline predictor for the CIBPU predictor introduces no more than ~1.12% - 2.20% overhead.)*

---

## 11. Phase 9: CIBPU Evaluation

*Status: Pending*

**Objective:** Evaluate the performance, security, and hardware storage overhead of the secure processor in comparison to the baseline, directly mirroring the claims in the CIBPU paper.

**Target Results to Extract:**
1. **Performance Overhead (IPC Degradation):**
   - **Single-threaded (RISC-V):** Measure the Instructions Per Cycle (IPC) across different context switch frequencies (e.g., 1000, 3000, 10000 CPS). The target performance degradation should be between **1.12% - 2.20%** compared to the baseline.
   - **SMT-2 (x86):** Measure the Harmonic mean (Hmeans) of IPC for paired workloads. The target performance degradation should be approximately **2.12%**.
2. **Hardware Storage Cost:**
   - Verify the theoretical storage overhead of the additional CIPHT and CIBTB components (e.g., additional PHT/BTB tags, FPTR, RPTR). The target overhead is approximately **59.3KB**.
3. **Security Validation:**
   - Confirm that the probability of Dangerous Evictions (DE) in the BTB drops to near-zero, validating the load-balancing index and replacement algorithms.

**Activities:**
- Parse `stats.txt` from the baseline results to establish the baseline IPC metrics.
- *To be filled: Simulation results for CIBPU.*
- *To be filled: Analysis and comparison against the target results.*

---

## 12. Conclusion

*Status: Pending*

**Summary:** 
- *To be filled: Final thoughts on the replication effort, comparison to paper's claims, and challenges encountered.*
