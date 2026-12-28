"""Round-3 additions to the campaign code (iteration round 3 of 4).

This package exists so that round 3 adds NO file to `src/rfi/` or `src/rfi_b/`: the freeze check of
the first freeze (`experiments/080_lockbox/verify_freeze.py`) lists every `*.py` file of those two
folders, so a new file there would make that check report a difference although no frozen file
changed. The 36 files of `experiments/080_lockbox/FREEZE_MANIFEST.txt` stay byte-identical.

Modules
    catalog_round3    the only door through which a round-3 script loads catalogue data
"""
