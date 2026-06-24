import m5  # type: ignore
from m5.objects import *  # type: ignore
import argparse
import sys
import os

# Add the directory containing caches.py to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from caches import *

parser = argparse.ArgumentParser(description="Run Baseline gem5 Simulation for CIBPU")
parser.add_argument("--cmd", type=str, required=True, help="Binary to execute")
parser.add_argument("--options", type=str, default="", help="Arguments for the binary")
parser.add_argument("--cpu-type", type=str, default="DerivO3CPU", help="CPU model")
parser.add_argument("--bp-type", type=str, default="TAGE_SC_L_64KB", help="Branch predictor")
parser.add_argument("--warmup-insts", type=int, default=1000000, help="Warmup instructions")
parser.add_argument("--maxinsts", type=int, default=11000000, help="Measurement instructions")
parser.add_argument("--cps", type=int, default=0, help="Context switches per second (CPS)")
parser.add_argument("--smt", action="store_true", help="Enable SMT")
args = parser.parse_args()

system = System()
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = '5GHz'
system.clk_domain.voltage_domain = VoltageDomain()
system.mem_mode = 'timing'
system.mem_ranges = [AddrRange('2GB')]

# Workloads
cmds = args.cmd.split(';')
system.workload = SEWorkload.init_compatible(cmds[0])
options = args.options.split(';')
processes = []
for i, cmd in enumerate(cmds):
    process = Process()
    process.cmd = [cmd]
    process.executable = cmd
    if i < len(options) and options[i]:
        process.cmd += options[i].split()
    processes.append(process)

# CPU
if args.cpu_type == "DerivO3CPU":
    system.cpu = DerivO3CPU()
else:
    system.cpu = TimingSimpleCPU()

# SMT config
system.cpu.numThreads = len(processes)
if args.smt:
    system.cpu.workload = processes
else:
    system.cpu.workload = processes[0]
if args.cpu_type == "DerivO3CPU":
    system.cpu.numThreads = len(processes)

if m5.defines.buildEnv.get('USE_RISCV_ISA', False):
    system.cpu.isa = [RiscvISA() for _ in range(system.cpu.numThreads)]
elif m5.defines.buildEnv.get('USE_X86_ISA', False):
    system.cpu.isa = [X86ISA() for _ in range(system.cpu.numThreads)]

# Branch predictor
#if args.bp_type == "TAGE_SC_L_64KB":
#    system.cpu.branchPred = TAGE_SC_L_64KB()
#elif args.bp_type == "CIBPU_BP":
#    try:
#        system.cpu.branchPred = CIBPU_BP()
#    except NameError:
#        print("Error: CIBPU_BP not found. Have you completed Phase 6?")
#        sys.exit(1)
#else:
#    system.cpu.branchPred = LocalBP()

# 8K-entry 8-way BTB
#system.cpu.branchPred.BTBEntries = 8192
#system.cpu.branchPred.BTBTagSize = 18

# Caches
system.cpu.icache = L1ICache()
system.cpu.dcache = L1DCache()
system.cpu.icache_port = system.cpu.icache.cpu_side
system.cpu.dcache_port = system.cpu.dcache.cpu_side

system.l2bus = L2XBar()
system.cpu.icache.mem_side = system.l2bus.cpu_side_ports
system.cpu.dcache.mem_side = system.l2bus.cpu_side_ports

system.l2cache = L2Cache()
system.l2cache.cpu_side = system.l2bus.mem_side_ports

system.l3bus = L2XBar()
system.l2cache.mem_side = system.l3bus.cpu_side_ports

system.l3cache = L3Cache()
system.l3cache.cpu_side = system.l3bus.mem_side_ports

system.membus = SystemXBar()
system.l3cache.mem_side = system.membus.cpu_side_ports

system.cpu.createInterruptController()
if m5.defines.buildEnv.get('USE_X86_ISA', False):
    for i in range(system.cpu.numThreads):
        system.cpu.interrupts[i].pio = system.membus.mem_side_ports
        system.cpu.interrupts[i].int_responder = system.membus.mem_side_ports
        system.cpu.interrupts[i].int_requestor = system.membus.cpu_side_ports

system.system_port = system.membus.cpu_side_ports
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports


system.cpu.createThreads()

system.cpu.max_insts_any_thread = args.maxinsts

root = Root(full_system=False, system=system)
m5.instantiate()

print(f"Beginning simulation with {args.cps} CPS!")

if args.cps > 0:
    # 5GHz clock = 5,000,000,000 ticks per second.
    # Actually m5.curTick() uses global ticks. By default 1 tick = 1 ps (10^12 ticks/s).
    # Let's assume 10^12 ticks per second.
    ticks_per_second = 1_000_000_000_000
    ticks_per_switch = ticks_per_second // args.cps
    
    while True:
        exit_event = m5.simulate(ticks_per_switch)
        cause = exit_event.getCause()
        
        if cause == "simulate() limit reached":
            # Context switch! Flush the branch predictor state.
            print(f"Context switch at tick {m5.curTick()}!")
            system.cpu.branchPred.flush()
        else:
            break
else:
    exit_event = m5.simulate()

print(f"Exited due to: {exit_event.getCause()} @ tick {m5.curTick()}")
print("Simulation finished normally. Dumping stats...")
m5.stats.dump()
