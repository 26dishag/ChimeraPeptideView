#!/usr/bin/env python3
"""
Gene launcher: creates a ChimeraX script for a given gene.
Run from terminal:  python gene_launcher.py GENE
Example:            python gene_launcher.py CXCL17

This creates run_<GENE>.py in this folder. Open that file in ChimeraX
(drag and drop or File → Open) to run peptides + all layers for that gene.
"""
import os
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python gene_launcher.py GENE")
        print("Example: python gene_launcher.py CXCL17")
        sys.exit(1)

    gene = sys.argv[1].strip()
    if not gene:
        print("Error: please provide a gene name.")
        sys.exit(1)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_name = f"run_{gene}.py"
    out_path = os.path.join(script_dir, out_name)

    content = f'''# ChimeraX script: run peptides + all layers for {gene}.
# Drag and drop this file into ChimeraX to run.

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import load_peptides_and_layers
load_peptides_and_layers.run_all(session, target_gene="{gene}")
'''

    with open(out_path, "w") as f:
        f.write(content)

    print(f"Created: {out_path}")
    print(f"Open this file in ChimeraX to run peptides + layers for {gene}.")


if __name__ == "__main__":
    main()
