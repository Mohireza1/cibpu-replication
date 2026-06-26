import os
import sys

def parse_stats(filepath):
    stats = {}
    if not os.path.exists(filepath):
        return stats
    with open(filepath, 'r') as f:
        for line in f:
            if line.strip() == '' or line.startswith('---'):
                continue
            parts = line.split()
            if len(parts) >= 2:
                key = parts[0]
                try:
                    val = float(parts[1])
                    stats[key] = val
                except ValueError:
                    pass
    return stats

def analyze(results_dir):
    print(f"--- Analyzing {results_dir} ---")
    for bench in sorted(os.listdir(results_dir)):
        bench_dir = os.path.join(results_dir, bench)
        if not os.path.isdir(bench_dir):
            continue
        stats_file = os.path.join(bench_dir, 'stats.txt')
        stats = parse_stats(stats_file)
        if not stats:
            continue
        
        ipc = stats.get('system.cpu.ipc', 0.0)
        cpi = stats.get('system.cpu.cpi', 0.0)
        
        # Branches
        branches = stats.get('system.cpu.commitStats0.numBranches', 0.0)
        if branches == 0.0:
            branches = stats.get('system.cpu.commit.branches', 0.0)
            
        # Branch mispredicts
        branch_misses = stats.get('system.cpu.commitStats0.branchMispredicts', 0.0)
        if branch_misses == 0.0:
            branch_misses = stats.get('system.cpu.commit.branchMispredicts', 0.0)
            
        mpki = (branch_misses / branches * 1000) if branches > 0 else 0.0
        
        print(f"[{bench}] IPC: {ipc:.4f} (CPI: {cpi:.4f}) | Branches: {branches} | Mispredicts: {branch_misses} | MPKI (per K branches): {mpki:.2f}")

if __name__ == '__main__':
    dirs = ['results/baseline_st', 'results/cibpu_st', 'results/baseline_smt2', 'results/cibpu_smt2']
    for d in dirs:
        analyze(d)
