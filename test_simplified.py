"""
Test the simplified auto-optimizer CLI

Simulates user input:
- 3 hotels
- 35, 30, 20 passengers
- 4 feeders
- 2 coaches
- Changi region
- Marina Bay Sands destination
"""

import subprocess
import sys

# Simulated input for the system
user_input = """3
35
25
15
5
2
Changi
Marina Bay Sands
yes
"""

def test_simplified_cli():
    """Test the simplified CLI."""
    print("=" * 90)
    print("  TESTING SIMPLIFIED AUTO-OPTIMIZER CLI")
    print("=" * 90)
    print("\nSimulated Input:")
    print("  Hotels: 3")
    print("  Passengers: [35, 25, 15] = 75 total")
    print("  Feeders: 5")
    print("  Coaches: 2")
    print("  Region: Changi")
    print("  Destination: Marina Bay Sands")
    print("\n" + "=" * 90 + "\n")
    
    # Run simplified_cli.py with piped input
    process = subprocess.Popen(
        [sys.executable, "simplified_cli.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(input=user_input)
    
    if process.returncode == 0:
        print(stdout)
        print("\n" + "=" * 90)
        print("[OK] SIMPLIFIED CLI TEST COMPLETED SUCCESSFULLY")
        print("=" * 90)
    else:
        print("STDOUT:")
        print(stdout)
        if stderr:
            print("\nSTDERR:")
            print(stderr)
        print("\n" + "=" * 90)
        print(f"[!] TEST FAILED - Return code: {process.returncode}")
        print("=" * 90)
        sys.exit(1)


if __name__ == "__main__":
    test_simplified_cli()
