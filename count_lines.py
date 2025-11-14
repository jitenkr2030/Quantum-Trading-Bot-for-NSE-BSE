import os

base_path = "/workspace/quantum-trading-bot"

print("="*70)
print("PHASE 2: INTELLIGENCE - IMPLEMENTATION COMPLETE")
print("="*70)

# Core modules
modules = [
    'backend/ml_models.py',
    'backend/quantum_ml.py',
    'backend/sentiment_analysis.py',
    'backend/data_pipeline.py',
    'backend/backtesting_engine.py',
    'backend/main_phase2.py',
    'backend/test_phase2.py'
]

print("\n📦 Core Modules:")
total_code = 0
for module in modules:
    path = os.path.join(base_path, module)
    if os.path.exists(path):
        with open(path, 'r') as f:
            lines = len(f.readlines())
            total_code += lines
            print(f"  ✓ {module:40s} {lines:>5} lines")

print(f"\n  Total Code: {total_code:>5} lines")

# Documentation
docs = [
    'PHASE2_IMPLEMENTATION_GUIDE.md',
    'PHASE2_README.md',
    'PHASE2_COMPLETE.md'
]

print("\n📚 Documentation:")
total_docs = 0
for doc in docs:
    path = os.path.join(base_path, doc)
    if os.path.exists(path):
        with open(path, 'r') as f:
            lines = len(f.readlines())
            total_docs += lines
            print(f"  ✓ {doc:40s} {lines:>5} lines")

print(f"\n  Total Documentation: {total_docs:>5} lines")

print("\n" + "="*70)
print(f"GRAND TOTAL: {total_code + total_docs:>5} lines")
print("="*70)
