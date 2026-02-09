import csv
from chimerax.core.commands import run
from chimerax.atomic import AtomicStructure

PEPTIDE_CSV = "/Users/dishagupta/Library/Mobile Documents/com~apple~CloudDocs/ChimeraData/exports.csv"

def _connector_model(session, coord1, coord2, element, name):
    """Create a minimal 2-atom structure at the given coordinates (for two big white dots)."""
    m = AtomicStructure(session, name=name)
    session.models.add([m])
    r1 = m.new_residue("UNK", "X", 1, " ")
    r2 = m.new_residue("UNK", "X", 2, " ")
    a1 = m.new_atom("CA", element)
    a1.coord = coord1
    r1.add_atom(a1)
    a2 = m.new_atom("CA", element)
    a2.coord = coord2
    r2.add_atom(a2)
    return m

def _new_structure_for_residues(session, parent_model, residues, name):
    """Create a new ChimeraX model containing only these residues."""
    new_model = AtomicStructure(session, name=name)
    session.models.add([new_model])
    atom_map = {}

    for res in residues:
        new_res = new_model.new_residue(res.name, res.chain_id, res.number, res.insertion_code)
        for atom in res.atoms:
            new_atom = new_model.new_atom(atom.name, atom.element)
            new_atom.coord = atom.coord
            new_res.add_atom(new_atom)
            atom_map[atom] = new_atom

    for bond in parent_model.bonds:
        a1, a2 = bond.atoms
        if a1 in atom_map and a2 in atom_map:
            new_model.new_bond(atom_map[a1], atom_map[a2])

    return new_model

def _hotspot_intervals(row):
    """Return list of (start, end) for each Hotspot1/2/3 interval that has valid values."""
    intervals = []
    for key in ("Hotspot1_Start", "Hotspot2_Start", "Hotspot3_Start"):
        end_key = key.replace("_Start", "_End")
        try:
            s = row.get(key, "").strip()
            e = row.get(end_key, "").strip()
            if s and e:
                start_val = int(s)
                end_val = int(e)
                intervals.append((start_val, end_val))
        except (ValueError, TypeError):
            pass
    return intervals

def load_peptides(session, target_gene="CXCL14", chain_id="A"):

    try:
        with open(PEPTIDE_CSV, newline='') as f:
            rows = list(csv.DictReader(f))
    except Exception as e:
        session.logger.error(f"Failed to read peptide CSV: {e}")
        return

    gene_rows = [r for r in rows if (r.get("Gene") or "").strip() == target_gene]
    if not gene_rows:
        session.logger.error(f"No peptide rows found for gene '{target_gene}'")
        return

    uni = gene_rows[0].get("UniProt_ID")
    if not uni:
        session.logger.error(f"UniProt_ID missing for gene '{target_gene}'")
        return

    run(session, "close")
    run(session, f"open alphafold:{uni}")

    models = [m for m in session.models.list() if isinstance(m, AtomicStructure)]
    if not models:
        session.logger.error("Failed to load AlphaFold structure")
        return

    full = models[-1]
    full.name = f"{target_gene}_full {uni}"

    run(session, f"cartoon #{full.id_string}")
    run(session, f"hide #{full.id_string} atoms,bonds")
    run(session, f"color #{full.id_string} gray")

    chains = [c for c in full.chains if c.chain_id == chain_id]
    if not chains:
        session.logger.error(f"Chain '{chain_id}' not found.")
        return
    chain = chains[0]

    # Dibasic residues (KK, KR, RK, RR) as sticks on full
    residues_ordered = sorted(chain.existing_residues, key=lambda r: (r.number, r.insertion_code or ""))
    dibasic_numbers = set()
    for i in range(len(residues_ordered) - 1):
        r1, r2 = residues_ordered[i], residues_ordered[i + 1]
        if r1.name in ("LYS", "ARG") and r2.name in ("LYS", "ARG"):
            dibasic_numbers.add(r1.number)
            dibasic_numbers.add(r2.number)
    if dibasic_numbers:
        spec = ",".join(str(n) for n in sorted(dibasic_numbers))
        run(session, f"show #{full.id_string}:{spec} atoms")
        run(session, f"show #{full.id_string}:{spec} bonds")
        run(session, f"style #{full.id_string}:{spec} stick")

    # Cysteine as purple sticks on full
    cys_numbers = {res.number for res in chain.existing_residues if res.name == "CYS"}
    if cys_numbers:
        spec = ",".join(str(n) for n in sorted(cys_numbers))
        run(session, f"show #{full.id_string}:{spec} atoms")
        run(session, f"show #{full.id_string}:{spec} bonds")
        run(session, f"style #{full.id_string}:{spec} stick")
        run(session, f"color #{full.id_string}:{spec} purple")

    existing_numbers = {res.number for res in chain.existing_residues}

    for r in gene_rows:
        try:
            start = int(r["Start"])
            end   = int(r["End"])
        except Exception:
            continue
        session.logger.info(f"Processing peptide {start}-{end}")

        try:
            existing_numbers = {res.number for res in chain.existing_residues}
            all_chain_res = list(chain.existing_residues)
            hotspot_intervals = [(s, e) for (s, e) in _hotspot_intervals(r) if s in existing_numbers and e in existing_numbers]

            # Peptide + hotspot layer (yellow + orange)
            frag = _new_structure_for_residues(
                session, full, all_chain_res, name=f"{target_gene}_{start}_{end}"
            )
            run(session, f"mcopy #{full.id_string} toAtoms #{frag.id_string} settings p")
            run(session, f"hide #{frag.id_string} atoms,bonds")
            run(session, f"~cartoon #{frag.id_string}")
            run(session, f"cartoon #{frag.id_string}:{start}-{end}")
            run(session, f"color #{frag.id_string}:{start}-{end} yellow")
            for (hs_start, hs_end) in hotspot_intervals:
                run(session, f"cartoon #{frag.id_string}:{hs_start}-{hs_end}")
                run(session, f"color #{frag.id_string}:{hs_start}-{hs_end} orange")
            if dibasic_numbers:
                spec = ",".join(str(n) for n in sorted(dibasic_numbers))
                run(session, f"show #{frag.id_string}:{spec} atoms")
                run(session, f"show #{frag.id_string}:{spec} bonds")
                run(session, f"style #{frag.id_string}:{spec} stick")
            if cys_numbers:
                spec = ",".join(str(n) for n in sorted(cys_numbers))
                run(session, f"show #{frag.id_string}:{spec} atoms")
                run(session, f"show #{frag.id_string}:{spec} bonds")
                run(session, f"style #{frag.id_string}:{spec} stick")
                run(session, f"color #{frag.id_string}:{spec} purple")

            # Minus layer (remainder, pink)
            rem = _new_structure_for_residues(
                session, full, all_chain_res, name=f"{target_gene}_minus_{start}_{end}"
            )
            run(session, f"mcopy #{full.id_string} toAtoms #{rem.id_string} settings p")
            run(session, f"hide #{rem.id_string} atoms,bonds")
            run(session, f"cartoon #{rem.id_string}")
            run(session, f"~cartoon #{rem.id_string}:{start}-{end}")
            run(session, f"color #{rem.id_string} pink")
            if dibasic_numbers:
                spec = ",".join(str(n) for n in sorted(dibasic_numbers))
                run(session, f"show #{rem.id_string}:{spec} atoms")
                run(session, f"show #{rem.id_string}:{spec} bonds")
                run(session, f"style #{rem.id_string}:{spec} stick")
            if cys_numbers:
                spec = ",".join(str(n) for n in sorted(cys_numbers))
                run(session, f"show #{rem.id_string}:{spec} atoms")
                run(session, f"show #{rem.id_string}:{spec} bonds")
                run(session, f"style #{rem.id_string}:{spec} stick")
                run(session, f"color #{rem.id_string}:{spec} purple")

            # Minus-both layer (full minus peptide and minus hotspots)
            minus_both = _new_structure_for_residues(
                session, full, all_chain_res, name=f"{target_gene}_minus_both_{start}_{end}"
            )
            run(session, f"mcopy #{full.id_string} toAtoms #{minus_both.id_string} settings p")
            run(session, f"hide #{minus_both.id_string} atoms,bonds")
            run(session, f"cartoon #{minus_both.id_string}")
            run(session, f"~cartoon #{minus_both.id_string}:{start}-{end}")
            for (hs_start, hs_end) in hotspot_intervals:
                run(session, f"~cartoon #{minus_both.id_string}:{hs_start}-{hs_end}")
            run(session, f"color #{minus_both.id_string} pink")
            if dibasic_numbers:
                spec = ",".join(str(n) for n in sorted(dibasic_numbers))
                run(session, f"show #{minus_both.id_string}:{spec} atoms")
                run(session, f"show #{minus_both.id_string}:{spec} bonds")
                run(session, f"style #{minus_both.id_string}:{spec} stick")
            if cys_numbers:
                spec = ",".join(str(n) for n in sorted(cys_numbers))
                run(session, f"show #{minus_both.id_string}:{spec} atoms")
                run(session, f"show #{minus_both.id_string}:{spec} bonds")
                run(session, f"style #{minus_both.id_string}:{spec} stick")
                run(session, f"color #{minus_both.id_string}:{spec} purple")

            # Connector layer: two big white dots at flanking positions (or peptide ends)
            prev_num = (start - 1) if (start - 1) in existing_numbers else max((n for n in existing_numbers if n < start), default=None)
            next_num = (end + 1) if (end + 1) in existing_numbers else min((n for n in existing_numbers if n > end), default=None)
            left_num = prev_num if prev_num is not None else start
            right_num = next_num if next_num is not None else end
            res_by_num = {}
            for res in chain.existing_residues:
                try:
                    n = int(getattr(res, "number", res.number))
                    if n not in res_by_num:
                        res_by_num[n] = res
                except (TypeError, ValueError):
                    pass
            res_left = res_by_num.get(left_num) or res_by_num.get(start)
            res_right = res_by_num.get(right_num) or res_by_num.get(end)
            ca_left = next((a for a in res_left.atoms if a.name == "CA"), None) if res_left else None
            ca_right = next((a for a in res_right.atoms if a.name == "CA"), None) if res_right else None
            if ca_left and ca_right:
                try:
                    c1 = getattr(ca_left.coord, "copy", lambda: ca_left.coord)()
                    c2 = getattr(ca_right.coord, "copy", lambda: ca_right.coord)()
                    conn = _connector_model(
                        session, c1, c2, ca_left.element,
                        name=f"{target_gene}_connector_{start}_{end}",
                    )
                    run(session, f"mcopy #{full.id_string} toAtoms #{conn.id_string} settings p")
                    run(session, f"show #{conn.id_string} atoms")
                    run(session, f"hide #{conn.id_string} bonds")
                    run(session, f"style #{conn.id_string} sphere")
                    run(session, f"size #{conn.id_string} atomRadius 2.5")
                    run(session, f"color #{conn.id_string} white")
                except Exception as conn_err:
                    session.logger.warning(f"Connector for {start}-{end} failed: {conn_err}")
            else:
                session.logger.warning(f"Connector dots skipped for {start}-{end}: no CA at {left_num}/{right_num}.")
        except Exception as e:
            session.logger.warning(f"Failed to create layers for peptide {start}-{end}: {e}")
            continue

    # Minus-all layer (full minus every peptide range)
    all_chain_res = list(chain.existing_residues)
    peptide_ranges = []
    for r in gene_rows:
        try:
            peptide_ranges.append((int(r["Start"]), int(r["End"])))
        except (ValueError, TypeError, KeyError):
            pass
    if peptide_ranges and all_chain_res:
        rem_all = _new_structure_for_residues(
            session, full, all_chain_res, name=f"{target_gene}_minus_all"
        )
        run(session, f"mcopy #{full.id_string} toAtoms #{rem_all.id_string} settings p")
        run(session, f"hide #{rem_all.id_string} atoms,bonds")
        run(session, f"cartoon #{rem_all.id_string}")
        for (s, e) in peptide_ranges:
            run(session, f"~cartoon #{rem_all.id_string}:{s}-{e}")
        run(session, f"color #{rem_all.id_string} pink")
        if dibasic_numbers:
            spec = ",".join(str(n) for n in sorted(dibasic_numbers))
            run(session, f"show #{rem_all.id_string}:{spec} atoms")
            run(session, f"show #{rem_all.id_string}:{spec} bonds")
            run(session, f"style #{rem_all.id_string}:{spec} stick")
        if cys_numbers:
            spec = ",".join(str(n) for n in sorted(cys_numbers))
            run(session, f"show #{rem_all.id_string}:{spec} atoms")
            run(session, f"show #{rem_all.id_string}:{spec} bonds")
            run(session, f"style #{rem_all.id_string}:{spec} stick")
            run(session, f"color #{rem_all.id_string}:{spec} purple")

    run(session, "view")
    session.logger.info(f"Loaded {len(gene_rows)} peptide segment(s) for gene {target_gene}")


if __name__ == "__main__":
    load_peptides(session)
