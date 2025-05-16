#!/usr/bin/env python3


# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: convert amino acid from one to three + format it for mutations.txt file used to look for variant to color (aspicov/aspicmv/microbiomic)

import sys
import re

aa_1_to_3 = {
    'A': 'Ala', 'R': 'Arg', 'N': 'Asn', 'D': 'Asp', 'C': 'Cys',
    'Q': 'Gln', 'E': 'Glu', 'G': 'Gly', 'H': 'His', 'I': 'Ile',
    'L': 'Leu', 'K': 'Lys', 'M': 'Met', 'F': 'Phe', 'P': 'Pro',
    'S': 'Ser', 'T': 'Thr', 'W': 'Trp', 'Y': 'Tyr', 'V': 'Val',
    '*': 'Ter',
}

def convert(entry):
    match = re.match(r"([A-Z])(\d+)([A-Z])", entry[0])
    if not match:
        return entry
    from_aa, position, to_aa = match.groups()
    try:
        three_from = aa_1_to_3[from_aa]
        three_to = aa_1_to_3[to_aa]
    except KeyError:
        return entry
    return [f"p.{three_from}{position}{three_to}", entry[1]]

def main():
    import ast
    data = sys.stdin.read()
    mutations = ast.literal_eval(data.strip())
    converted = [convert(m) for m in mutations]
    for c in converted:
        print(c)

if __name__ == "__main__":
    main()
