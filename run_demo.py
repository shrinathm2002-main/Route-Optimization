"""Run successful optimization demo"""
import subprocess
import sys

# Valid input: 3 hotels, 50+20 passengers (one >13), 3 feeders, 2 coaches, West region, Zoo
user_input = """2
50
20
3
2
West
Singapore Zoo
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
