#!/usr/bin/env python3 

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: Get amino acid formated mutations from nucleotidic position and amino acids

import re
import math

# input
input_table = """
Index-nt    AA  changed AA
15    E   E,A,G
100    F   A,S,C
250 S   T
"""

lines = input_table.strip().splitlines()
header = re.split(r'\s+', lines[0])
data_lines = lines[1:]

for line in data_lines:
    parts = re.split(r'\s+', line.strip())
    index_nt = int(parts[0])
    original_aa = parts[1]
    changed_aas = parts[2].split(',')

    position = math.floor(index_nt / 3) + 1
    
    output = ','.join(f"{original_aa}{position}{aa}" for aa in changed_aas)
    print(output)