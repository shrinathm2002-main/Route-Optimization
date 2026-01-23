"""Quick demo with valid input"""
import subprocess
import sys

user_input = """2
45
35
5
2
Changi
Marina Bay Sands
yes
"""

process = subprocess.Popen(
    [sys.executable, "simplified_cli.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

stdout, _ = process.communicate(input=user_input)
print(stdout)
