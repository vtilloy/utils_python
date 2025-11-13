#!/usr/bin/env python3

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: Add color to NGS variants vcf annoted file (from aspicov/aspicmv/microbiomic) according to different parameters and presence into a reference.txt file 
# Version3 

import pandas as pd
import openpyxl
import json
import re
import argparse

with open('reference.txt', 'r') as f:
    mutation_list = json.load(f)


def str_to_float(value):
    try:
        return float(str(value).replace(',', '.'))
    except Exception:
        return 0.0


def extract_ann_fields(info):
    effect_level = ""
    gene_name = ""
    aa_mut = ""

    ann_match = re.search(r"ANN=([^;]+)", info)
    if not ann_match:
        return effect_level, gene_name, aa_mut

    ann_entries = ann_match.group(1).split(",")
    first_ann = ann_entries[0]
    fields = first_ann.split("|")

    if len(fields) > 2:
        effect_level = fields[2] or ""

    if len(fields) > 3:
        gene_name = fields[3] or ""

    for token in fields:
        if token.startswith("p.") or re.match(r"p\.[A-Za-z]{1,3}\d+", token):
            aa_mut = token
            break

    if not aa_mut and len(fields) > 10:
        candidate = fields[10]
        if candidate.startswith("p.") or re.match(r"p\.[A-Za-z]{1,3}\d+", candidate):
            aa_mut = candidate

    return effect_level, gene_name, aa_mut


def process_vcf(vcf_file, output_file):
    rows = []

    with open(vcf_file, 'r') as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue

            parts = line.rstrip('\n').split('\t')
            if len(parts) < 8:
                continue

            chrom = parts[0]
            pos = parts[1]
            ref = parts[3]
            alt = parts[4]
            qual = str_to_float(parts[5]) if parts[5] != '.' else 0.0
            info = parts[7]

            gene = ""
            depth, af = 0, 0.0
            amino_acid_mutation = ""
            prediction_mutation_impact = "PASS"

            for kv in info.split(';'):
                if kv.startswith("DP="):
                    try:
                        depth = int(kv.split("=", 1)[1])
                    except:
                        depth = 0
                elif kv.startswith("AF="):
                    af = str_to_float(kv.split("=", 1)[1])

            effect_level, gene_name, aa_mut = extract_ann_fields(info)
            if effect_level:
                prediction_mutation_impact = effect_level

            gene = gene_name
            amino_acid_mutation = aa_mut

            rows.append([
                chrom,
                gene,
                ref,
                alt,
                qual,
                depth,
                af,
                prediction_mutation_impact,
                amino_acid_mutation
            ])

    df = pd.DataFrame(rows, columns=[
        "reference",
        "gene",
        "REF",
        "ALT",
        "quality",
        "depth",
        "allelic_frequency",
        "prediction_mutation_impact",
        "amino_acid_mutation"
    ])

    writer = pd.ExcelWriter(output_file, engine='openpyxl')
    df.to_excel(writer, sheet_name="Results", index=False)
    ws = writer.sheets["Results"]

    color_map = {
        'green': 'C1FFC1',
        'yellow': 'FFFFE0',
        'orange': 'FFDAB9',
        'red': 'FFB6C1',
        'dark_red': 'FF6347',
        'blue': 'ADD8E6',
        'gray': '778899'
    }

    for excel_row_index, row in enumerate(df.itertuples(index=False), start=2):
        gene_val = row.gene
        aa_mut = row.amino_acid_mutation
        af = row.allelic_frequency
        color = None

        if aa_mut and any(aa_mut == m[0] and gene_val == m[1] for m in mutation_list):
            try:
                if af <= 0.002:
                    color = color_map['green']
                elif 0.002 < af <= 0.02:
                    color = color_map['yellow']
                elif 0.02 < af <= 0.5:
                    color = color_map['orange']
                elif 0.5 < af < 1.0:
                    color = color_map['red']
                elif af == 1.0:
                    color = color_map['dark_red']
            except Exception:
                color = None
        else:
            if aa_mut and "del" in aa_mut:
                color = color_map['blue']
            elif aa_mut and "Stop" in aa_mut:
                color = color_map['gray']

        if color:
            for cells in ws.iter_rows(min_row=excel_row_index, max_row=excel_row_index,
                                      min_col=1, max_col=len(df.columns)):
                for cell in cells:
                    cell.fill = openpyxl.styles.PatternFill(start_color=color,
                                                            end_color=color,
                                                            fill_type='solid')

    wb = writer.book
    legend = wb.create_sheet("Legend")
    legend_entries = [
        ("Mutation in resistance list (AF ≤ 0.002)", color_map['green']),
        ("Mutation in resistance list (0.002 < AF ≤ 0.02)", color_map['yellow']),
        ("Mutation in resistance list (0.02 < AF ≤ 0.5)", color_map['orange']),
        ("Mutation in resistance list (0.5 < AF < 1.0)", color_map['red']),
        ("Mutation in resistance list (AF = 1.0)", color_map['dark_red']),
        ("Deletion (del in AA annotation)", color_map['blue']),
        ("Stop codon (Stop in AA annotation)", color_map['gray']),
    ]
    for i, (desc, col) in enumerate(legend_entries, start=1):
        cell = legend.cell(row=i, column=1, value=desc)
        cell.fill = openpyxl.styles.PatternFill(start_color=col, end_color=col, fill_type='solid')

    writer.close()

def main():
    parser = argparse.ArgumentParser(description="VCF → Excel report (final layout with impact column).")
    parser.add_argument("vcf_file", help="Input VCF file")
    parser.add_argument("output_file", help="Output Excel file (.xlsx)")
    args = parser.parse_args()
    process_vcf(args.vcf_file, args.output_file)

if __name__ == "__main__":
    main()