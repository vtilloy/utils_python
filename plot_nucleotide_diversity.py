#!/usr/bin/env python3 

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: Plots (barplot, heatmap and boxplot) from nucleotide_diversity.sh results

import pandas as pd
import plotly.express as px
import plotly.io as pio
import os, sys

genome_file = sys.argv[1]
pergene_file = sys.argv[2]
outdir = sys.argv[3]
os.makedirs(outdir, exist_ok=True)


# Barplot (genome diversity)
genome_df = pd.read_csv(genome_file, sep="\t")
fig1 = px.bar(genome_df, x="Sample", y="PercentDiversity", title="Genome-wide Nucleotide Diversity (%) per Sample",
              labels={"PercentDiversity": "Genome SNP %"})
pio.write_html(fig1, file=f"{outdir}/genome_nucdiv_barplot.html", auto_open=False)


# Heatmap (gene diversity)
gene_df = pd.read_csv(pergene_file, sep="\t")
gene_df.columns = gene_df.columns.str.strip()
gene_df["PercentDiversity"] = pd.to_numeric(gene_df["PercentDiversity"], errors="coerce")
heatmap_df = gene_df.pivot_table(index="GeneID", columns="Sample", values="PercentDiversity", aggfunc="mean").fillna(0)
#print(heatmap_df.shape)
fig2 = px.imshow(
    heatmap_df,
    labels=dict(x="Sample", y="GeneID", color="Diversity %"),
    color_continuous_scale="Viridis",
#    title="Per-gene Nucleotide Diversity (%) Heatmap",
    aspect="auto"
)
pio.write_html(fig2, file=f"{outdir}/per_gene_nucdiv_heatmap.html", auto_open=False)


# Boxplot (gene diversity)
fig3 = px.box(gene_df, x="Sample", y="PercentDiversity", title="Per-gene Diversity Distribution per Sample",
              labels={"PercentDiversity": "Gene SNP %"}, points="all")
pio.write_html(fig3, file=f"{outdir}/per_gene_nucdiv_boxplot.html", auto_open=False)