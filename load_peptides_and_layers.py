"""
Run peptides + all layers in one go. Drag and drop this file into ChimeraX.
Layers: relASA, conservation (all), conservation (mammals), pathogenicity.
Uses default gene CXCL14. Run load_peptides.py by itself to change the gene.
"""
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from load_peptides import load_peptides
from load_asa import load_conservation_layer as load_asa_layer
from load_conservation_all import load_conservation_layer as load_conservation_all_layer
from load_conservation_mammals import load_conservation_layer as load_conservation_mammals_layer
from load_pathogenicity import load_conservation_layer as load_pathogenicity_layer


def run_all(session, target_gene="CXCL14"):
    """Load peptides then all four layers: relASA, cons all, cons mammals, pathogenicity."""
    load_peptides(session, target_gene=target_gene)
    for name, load_fn in [
        ("relASA", load_asa_layer),
        ("conservation (all)", load_conservation_all_layer),
        ("conservation (mammals)", load_conservation_mammals_layer),
        ("pathogenicity", load_pathogenicity_layer),
    ]:
        try:
            load_fn(session)
        except Exception as e:
            session.logger.warning(f"Layer {name} failed: {e}")


if __name__ == "__main__":
    run_all(session)
