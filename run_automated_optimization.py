"""
Automated optimization run with real data.

Demonstrates optimization for top destinations without interactive input.
"""

from real_data_loader import load_real_data
from run_real_data_optimization import RealDataOptimizer

print("\n" + "="*90)
print("  SINGAPORE ROUTE OPTIMIZER - AUTOMATED RUN WITH REAL DATA")
print("="*90)
print()

# Create optimizer
optimizer = RealDataOptimizer()

# Load data summary
optimizer.loader.get_summary()

# Run batch optimization for top 5 destinations
print("\n" + "="*90)
print("  RUNNING OPTIMIZATION FOR TOP 5 DESTINATIONS")
print("="*90)

optimizer.optimize_top_destinations()

# Run full system analysis
print("\n" + "="*90)
print("  FULL SYSTEM CAPACITY ANALYSIS")
print("="*90)

optimizer.optimize_all_passengers()

print("\n" + "="*90)
print("  OPTIMIZATION COMPLETE")
print("="*90)
print("""
Next Steps:
1. To optimize specific destination: python run_real_data_optimization.py
2. To view detailed analysis: python generate_real_data_report.py
3. To explore data interactively: python real_data_cli.py

All optimizations use your real data from: April - test1_or (2).xlsx
""")
print("="*90 + "\n")
