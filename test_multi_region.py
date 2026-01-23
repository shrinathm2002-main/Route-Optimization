"""
Test simplified auto-optimizer with different Singapore regions
"""

import subprocess
import sys

test_scenarios = [
    {
        "name": "Changi Region to Marina Bay",
        "input": "3\n35\n25\n15\n5\n2\nChangi\nMarina Bay Sands\nyes\n",
        "desc": "3 hotels (Changi area), 75 pax, 5 feeders, 2 coaches"
    },
    {
        "name": "West Region to Zoo",
        "input": "2\n40\n30\n4\n2\nWest\nSingapore Zoo\nyes\n",
        "desc": "2 hotels (Jurong area), 70 pax, 4 feeders, 2 coaches"
    },
    {
        "name": "North Region to Sentosa",
        "input": "3\n20\n20\n20\n4\n2\nNorth\nSentosa Island\nyes\n",
        "desc": "3 hotels (North area), 60 pax, 4 feeders, 2 coaches"
    },
]

def run_test(scenario):
    """Run a single test scenario."""
    print("\n" + "=" * 90)
    print(f"  TEST: {scenario['name']}")
    print("=" * 90)
    print(f"\nDescription: {scenario['desc']}")
    print("\nRunning optimization...\n")
    
    process = subprocess.Popen(
        [sys.executable, "simplified_cli.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(input=scenario['input'])
    
    if process.returncode == 0:
        # Extract just the final report
        if "[OK] OPTIMIZATION COMPLETE" in stdout:
            # Find the final report section
            lines = stdout.split("\n")
            start_idx = -1
            for i, line in enumerate(lines):
                if "FINAL OPTIMIZATION REPORT" in line:
                    start_idx = i
                    break
            
            if start_idx >= 0:
                # Print from final report to end
                report = "\n".join(lines[start_idx:])
                print(report)
            else:
                # Just print last part
                print("\n".join(lines[-25:]))
            
            print(f"[OK] {scenario['name']} - SUCCESS")
            return True
    else:
        print(f"[!] {scenario['name']} - FAILED")
        if "failed" in stdout.lower():
            # Find error line
            for line in stdout.split("\n"):
                if "failed" in line.lower() or "[!]" in line:
                    print(f"  {line}")
        return False


def main():
    """Run all test scenarios."""
    print("=" * 90)
    print("  SINGAPORE TRANSPORT OPTIMIZER - MULTI-REGION TEST")
    print("=" * 90)
    print("\nTesting optimization for different regions of Singapore...")
    
    results = []
    for scenario in test_scenarios:
        success = run_test(scenario)
        results.append((scenario['name'], success))
    
    print("\n" + "=" * 90)
    print("  TEST SUMMARY")
    print("=" * 90)
    
    for name, success in results:
        status = "[OK]" if success else "[!]"
        print(f"{status} {name}")
    
    passed = sum(1 for _, s in results if s)
    total = len(results)
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n[OK] ALL TESTS PASSED - System works for all Singapore regions!")
    else:
        print(f"\n[!] {total - passed} test(s) failed")


if __name__ == "__main__":
    main()
