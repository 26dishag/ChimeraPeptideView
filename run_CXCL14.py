# ChimeraX script: run peptides + all layers for CXCL14.
# Open this file in ChimeraX (File > Open) or run: runscript run_CXCL14.py

import os
import sys

try:
    session
except NameError:
    session = None
    try:
        from Qt.QtWidgets import QApplication
        app = QApplication.instance()
        if app is not None:
            session = getattr(app, 'session', None)
            if session is None:
                for w in app.topLevelWidgets():
                    session = getattr(w, 'session', None)
                    if session is not None:
                        break
    except Exception:
        pass
    if session is None:
        raise RuntimeError('No ChimeraX session. Use command line: runscript run_CXCL14.py')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import load_peptides_and_layers
load_peptides_and_layers.run_all(session, target_gene="CXCL14")
