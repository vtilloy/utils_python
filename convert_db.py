#!/usr/bin/env python3 
# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: Convert mutation data from xls db into file usable for microbiomic

import sys
import re

AA = {
    'A': 'Ala', 'C': 'Cys', 'D': 'Asp', 'E': 'Glu', 'F': 'Phe',
    'G': 'Gly', 'H': 'His', 'I': 'Ile', 'K': 'Lys', 'L': 'Leu',
    'M': 'Met', 'N': 'Asn', 'P': 'Pro', 'Q': 'Gln', 'R': 'Arg',
    'S': 'Ser', 'T': 'Thr', 'V': 'Val', 'W': 'Trp', 'Y': 'Tyr'
}

def convert_mutation(mut):
    m = re.match(r'^([A-Z])(\d+)([A-Z])$', mut)
    if not m:
        return None
    ref, pos, alt = m.groups()
    return f"p.{AA[ref]}{pos}{AA[alt]}"

with open(sys.argv[1]) as fin, open(sys.argv[2], 'w') as fout:
    for line in fin:
        line = line.strip()
        if not line:
            continue
        mut, gene = line.split('\t')
        hgvs = convert_mutation(mut)
        gene_fmt = f"HCMV{gene}"
        fout.write(f'    ["{hgvs}", "{gene_fmt}"],\n')