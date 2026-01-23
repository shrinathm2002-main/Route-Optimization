"""
Test Script for main_cli.py - Simulates user input to test interactive CLI

This script tests the full interactive optimization pipeline by simulating
user inputs without requiring manual terminal interaction.

Usage:
    python test_cli.py
"""

import subprocess
import sys

# Simulate user inputs for an interactive scenario:
# Scenario: 3 hotels (Changi, Jurong, East Coast), 85 passengers, Marina Bay Sands destination

user_input = """Changi Airport Hotel
45
Jurong Hotel
25
East Coast Resort
15
done
Marina Bay Sands
4
2
yes
"""

def test_interactive_cli():
    """Test the interactive CLI by piping simulated input."""
    print("=" * 90)
    print("  TESTING INTERACTIVE CLI - Simulated User Input")
    print("=" * 90)
    print("\nSimulated scenario:")
    print("  3 hotels: Changi (45 pax), Jurong (25 pax), East Coast (15 pax)")
    print("  Destination: Marina Bay Sands")
    print("  Fleet: 4 feeders, 2 coaches")
    print("\n" + "=" * 90)
    print()
    
    # Run main_cli.py with piped input
    process = subprocess.Popen(
        [sys.executable, "main_cli.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(input=user_input)
    
    if process.returncode == 0:
        print(stdout)
        print("\n" + "=" * 90)
        print("[OK] INTERACTIVE CLI TEST COMPLETED SUCCESSFULLY")
        print("=" * 90)
    else:
        print("STDOUT:")
        print(stdout)
        print("\nSTDERR:")
        print(stderr)
        print("\n" + "=" * 90)
        print(f"[!] TEST FAILED - Return code: {process.returncode}")
        print("=" * 90)
        sys.exit(1)


if __name__ == "__main__":
    test_interactive_cli()
