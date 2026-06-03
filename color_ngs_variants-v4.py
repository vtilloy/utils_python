#!/usr/bin/env python3

# adapted from https://gitlab.com/vtilloy/utils_python/color_ngs_variants-v2.py

import sys
import os
import pandas as pd
import openpyxl
import json
import re
import gzip

hcmv_resistance_mutations = sys.argv[1]
vcf_file = sys.argv[2]
output_dir = os.path.dirname(vcf_file)
output_file = os.path.join(output_dir, os.path.basename(vcf_file) + "_color.xlsx")

# Load mutation list from JSON file
with open(hcmv_resistance_mutations, 'r') as file:
    mutation_list = json.load(file)

# Function to convert strings to floats
def str_to_float(value):
    try:
        return float(str(value).replace(',', '.'))
    except Exception:
        return 0.0

# Extract annotation fields from VCF INFO column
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

# Process individual lines from the VCF file
def process_line(line, rows):
    if line.startswith("#") or not line.strip():
        return

    parts = line.rstrip('\n').split('\t')
    if len(parts) < 8:
        return

    chrom = parts[0]
    pos = parts[1]
    ref = parts[3]
    alt = parts[4]
    qual = str_to_float(parts[5]) if parts[5] != '.' else 0.0
    info = parts[7]

    gene = ""
    depth = 0
    af = 0.0
    amino_acid_mutation = ""
    prediction_mutation_impact = "PASS"

    if len(parts) >= 10:
        fmt_keys = parts[8].split(':')
        fmt_vals = parts[9].split(':')
        fmt_dict = dict(zip(fmt_keys, fmt_vals))

        if 'AF' in fmt_dict:
            af = str_to_float(fmt_dict['AF'].split(',')[0])
        elif 'AO' in fmt_dict and 'RO' in fmt_dict:
            ao = str_to_float(fmt_dict['AO'].split(',')[0])
            ro = str_to_float(fmt_dict['RO'])
            af = ao / (ao + ro) if (ao + ro) > 0 else 0.0

        if 'DP' in fmt_dict:
            try:
                depth = int(fmt_dict['DP'])
            except:
                depth = 0
    else:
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

    try:
        af = float(af)
    except (TypeError, ValueError):
        af = 0.0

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

# Process VCF file and generate the Excel output
def process_csv(vcf_file, output_file):
    rows = []

    # Process either gzipped or uncompressed VCF files
    if vcf_file.endswith('.gz'):
        with gzip.open(vcf_file, 'rt', encoding='ISO-8859-1') as f:
            for line in f:
                process_line(line, rows)
    else:
        with open(vcf_file, 'r', encoding='ISO-8859-1') as f:
            for line in f:
                process_line(line, rows)

    # Create a DataFrame and process the data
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

    # Ensure allelic_frequency column is float
    df['allelic_frequency'] = pd.to_numeric(df['allelic_frequency'], errors='coerce').fillna(0.0)

    # Create Excel writer and write DataFrame to Excel
    writer = pd.ExcelWriter(output_file, engine='openpyxl')
    df.to_excel(writer, sheet_name="Results", index=False)
    ws = writer.sheets["Results"]

    # Define color mapping for the Excel sheet
    color_map = {
        'green': 'C1FFC1',
        'yellow': 'FFFFE0',
        'orange': 'FFDAB9',
        'red': 'FFB6C1',
        'dark_red': 'FF6347',
        'blue': 'ADD8E6',
        'gray': '778899'
    }

    # Apply color to rows based on mutation type
    for excel_row_index, row in enumerate(df.itertuples(index=False), start=2):
        gene_val = row.gene
        aa_mut = row.amino_acid_mutation
        color = None

        # Ensure af is a clean float for comparison
        try:
            af = float(row.allelic_frequency)
        except (TypeError, ValueError):
            af = 0.0

        if aa_mut and any(aa_mut == m[0] and gene_val == m[1] for m in mutation_list):
            if af <= 0.002:
                color = color_map['green']
            elif 0.002 < af <= 0.02:
                color = color_map['yellow']
            elif 0.02 < af <= 0.5:
                color = color_map['orange']
            elif 0.5 < af < 1.0:
                color = color_map['red']
            elif af >= 1.0:
                color = color_map['dark_red']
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

    # Add legend sheet to the Excel file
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
    process_csv(vcf_file, output_file)

if __name__ == "__main__":
    main()