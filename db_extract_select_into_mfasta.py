#!/usr/bin/env python3 

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: database extraction (sequence/date/patients/glims) then conversion into multifasta file 

import sqlite3
import os
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from Bio import SeqIO

# Step 1: simple.db
def create_simple_db(original_db_path='database.db', simple_db_path='simple-select.db'):
    src_conn = sqlite3.connect(original_db_path)
    dst_conn = sqlite3.connect(simple_db_path)

    src_cur = src_conn.cursor()
    dst_cur = dst_conn.cursor()

    dst_cur.execute('''
        CREATE TABLE IF NOT EXISTS Simple (
            gene TEXT,
            sequence TEXT,
            year TEXT,
            glims TEXT,
            patient_id TEXT,
            presence_mut_list TEXT
        )
    ''')

    src_cur.execute('''
        SELECT gene, sequence, year, glims, presence_mut_list 
        FROM Sequence 
        WHERE sequence IS NOT NULL AND sequence != "unknown"
        AND glims IS NOT NULL AND glims != ""
        AND gene IN ("UL54", "UL97")
    ''')
    seq_data = src_cur.fetchall()

    for gene, sequence, year, glims, presence_mut_list in seq_data:
        src_cur.execute('SELECT patient_id FROM Resistance_Genotypage_Demande WHERE glims_numero = ?', (glims,))
        match = src_cur.fetchone()

        if match:
            patient_id = match[0]

            year_prefixed = f'y{year}' if year else None
            glims_prefixed = f'g{glims}' if glims else None
            patient_id_prefixed = f'p{patient_id}' if patient_id else None

            dst_cur.execute('''
                INSERT INTO Simple (gene, sequence, year, glims, presence_mut_list, patient_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (gene, sequence, year_prefixed, glims_prefixed, presence_mut_list, patient_id_prefixed))

    dst_conn.commit()
    src_conn.close()
    dst_conn.close()

# Step 2: multifasta from simple.db
def generate_multifasta(simple_db_path='simple-select.db', output_fasta='output-select.fasta'):
    conn = sqlite3.connect(simple_db_path)
    cur = conn.cursor()

    cur.execute('SELECT gene, year, glims, presence_mut_list, patient_id, sequence FROM Simple')
    records = []

    for gene, year, glims, presence_mut_list, patient_id, sequence in cur.fetchall():
        header_parts = [gene, year, glims, presence_mut_list, patient_id]
        header = "-".join([str(part) for part in header_parts if part])
        seq = Seq(sequence)
        record = SeqRecord(seq, id=header, description="")
        records.append(record)

    SeqIO.write(records, output_fasta, "fasta")
    conn.close()


# Step 3: nucleotides to aminoacids
def generate_amino_acid_fasta(simple_db_path='simple-select.db', output_fasta='output-select-AA-interm.fasta', log_file='log.output-select'):
    conn = sqlite3.connect(simple_db_path)
    cur = conn.cursor()

    cur.execute('SELECT gene, year, glims, presence_mut_list, patient_id, sequence FROM Simple')
    records = []

    with open(log_file, 'w') as log:
        for gene, year, glims, presence_mut_list, patient_id, nucleotide_seq in cur.fetchall():
            header_parts = [gene, year, glims, presence_mut_list, patient_id]
            header = "-".join([str(part) for part in header_parts if part])

            try:
                aa_seq = Seq(nucleotide_seq).translate(to_stop=True)
                record = SeqRecord(aa_seq, id=header, description="")
                records.append(record)
            except Exception as e:
                log.write(f"Warning: Could not translate sequence for {header}: {e}\n")

    SeqIO.write(records, output_fasta, "fasta")
    conn.close()


# Step 4: remove empty sequences
def remove_empty_sequences(input_fasta='output-select-AA-interm.fasta', output_fasta='output-select-AA.fasta'):
    if not os.path.exists(input_fasta):
        raise FileNotFoundError(f"Input FASTA file not found: {input_fasta}")

    with open(input_fasta, 'r') as infile, open(output_fasta, 'w') as outfile:
        header = None
        sequence_lines = []

        for line in infile:
            line = line.strip()
            if line.startswith(">"):
                if header and sequence_lines and any(sequence_lines):
                    outfile.write(header + "\n" + "\n".join(sequence_lines) + "\n")
                header = line
                sequence_lines = []
            else:
                sequence_lines.append(line)

        if header and sequence_lines and any(sequence_lines):
            outfile.write(header + "\n" + "\n".join(sequence_lines) + "\n")


create_simple_db()
generate_multifasta()
generate_amino_acid_fasta()
remove_empty_sequences()