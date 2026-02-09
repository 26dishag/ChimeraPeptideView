import csv, tempfile, os
from chimerax.core.commands import run
from chimerax.atomic import AtomicStructure

CONS_CSV = "/Users/dishagupta/Library/Mobile Documents/com~apple~CloudDocs/ChimeraData/FULL_DATASET.csv"

def load_conservation_layer(session):
    models = [m for m in session.models.list() if isinstance(m, AtomicStructure)]
    if not models:
        session.logger.error("No models loaded. Run load_peptides.py first.")
        return

    full = models[0]  # full chain model
    parts = full.name.split()
    gene = parts[0].split("_full")[0]
    uni  = parts[-1]

    session.logger.info(f"Creating CONS layer for gene={gene}, accession={uni}")

    cons_rows = []
    with open(CONS_CSV, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            if (r.get("gene","").upper() == gene.upper()
                and r.get("accession","").upper() == uni.upper()):
                try:
                    pos = int(r["position"])
                    cons = float(r["pathogenicity"])
                    cons_rows.append((pos, cons))
                except:
                    pass

    if not cons_rows:
        session.logger.warning(f"No pathogenicity rows for {gene}/{uni}")
        return

    chain = "A"

    # ---- Create CONS fragment (new model) ----
    spec = " ".join(f"#{full.id_string}/{chain}:{pos}" for pos, _ in cons_rows)
    run(session, f"select {spec}")

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdb")
    tmp_path = tmp.name
    tmp.close()
    run(session, f"save {tmp_path} selectedOnly true")

    run(session, f"open {tmp_path}")
    new_models = [m for m in session.models.list() if isinstance(m, AtomicStructure)]
    cons_model = new_models[-1]
    cons_model.name = f"{gene}_pathogenicity_layer"

    run(session, "~select")

    # ---- Style + Color CONS layer ----
    run(session, f"cartoon #{cons_model.id_string}")

    # fixed scale
    fixed_min = 0.0
    fixed_max = 1

    # blue → white → red (10 bins)
    palette = [
        "#0000FF",  # blue
        "#3366FF",
        "#66A3FF",
        "#99CCFF",
        "#CCE5FF",
        "#FFFFFF",  # white (≈1.0)
        "#FFCCCC",
        "#FF9999",
        "#FF6666",
        "#FF0000"   # red
    ]

    for pos, cons in cons_rows:
        t = (cons - fixed_min) / (fixed_max - fixed_min)
        t = max(0.0, min(1.0, t))   # clip to [0,1]
        idx = int(t * 9)
        color = palette[idx]
        run(session, f"color #{cons_model.id_string}/{chain}:{pos} {color}")

    os.remove(tmp_path)

    run(session, f"order #{cons_model.id_string} last")
    run(session, "view")


if __name__ == "__main__":
    load_conservation_layer(session)
