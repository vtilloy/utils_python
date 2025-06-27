#!/usr/bin/env python3 

# from https://gitlab.com/vtilloy/utils_python 
# Purpose of the script: Generation of interactive html plots on coverage/depth/variant density per genes results

import pandas as pd
import plotly.express as px
import os

# === Input files ===
coverage_file = "merged_coverage_depth_summary.tsv"
variant_file = "merged_variant_density.tsv"
output_dir = "heatmaps_html"
os.makedirs(output_dir, exist_ok=True)

# === Load coverage data ===
df_cov = pd.read_csv(coverage_file, sep="\t")
genes = df_cov["gene"]

# Extract mean depth
mean_depth_df = df_cov[[col for col in df_cov.columns if col.endswith("mean_depth")]]
mean_depth_df.index = genes

# Extract fraction covered
fraction_df = df_cov[[col for col in df_cov.columns if col.endswith("fraction_covered")]]
fraction_df.index = genes

# === Load variant density ===
df_var = pd.read_csv(variant_file, sep="\t")
genes_var = df_var["gene"]
variant_density_df = df_var[[col for col in df_var.columns if col.endswith("variant_density")]]
variant_density_df.index = genes_var

# === Function to plot interactive heatmap ===
def plot_interactive_heatmap(df, title, filename, colorscale="Viridis"):
    fig = px.imshow(
        df,
        labels=dict(x="Sample", y="Gene", color=title),
        x=df.columns,
        y=df.index,
        color_continuous_scale=colorscale,
        aspect="auto",
    )
    fig.update_layout(title=title, autosize=True, margin=dict(l=60, r=40, t=60, b=60))
    fig.write_html(os.path.join(output_dir, filename))
    print(f"Saved: {filename}")

# === Plot all heatmaps ===
plot_interactive_heatmap(mean_depth_df, "Mean Depth per Gene", "mean_depth_heatmap.html", "Viridis")
plot_interactive_heatmap(fraction_df, "Fraction Covered per Gene", "fraction_covered_heatmap.html", "YlGnBu")
plot_interactive_heatmap(variant_density_df, "Variant Density per Gene", "variant_density_heatmap.html", "Magma")