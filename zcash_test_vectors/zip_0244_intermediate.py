#!/usr/bin/env python3
"""Intermediate digests for the original ZIP 244 transactions.

Join rows to zip_0244 by txid. Node names follow the ZIP's section labels.
S.2 nodes are qualified by 'shielded' or the transparent hash type byte.
An absent subtree contributes no child nodes.
"""

from . import transaction_hash as h
from .output import render_args, render_tv
from .zip_0143 import SIGHASH_ALL
from .zip_0244 import cases


def transaction_nodes(tx):
    # S.1, S.3 and S.4 reuse T.1, T.3 and T.4.
    yield "T.1", h.header_digest(tx)
    yield "T.2", h.transparent_digest(tx)
    if tx.vin or tx.vout:
        yield "T.2a", h.prevouts_sig_digest(tx, SIGHASH_ALL)
        yield "T.2b", h.sequence_sig_digest(tx, SIGHASH_ALL)
        yield "T.2c", h.outputs_sig_digest(tx, SIGHASH_ALL, None)
    yield "T.3", h.sapling_digest(tx)
    if tx.vSpendsSapling or tx.vOutputsSapling:
        yield "T.3a", h.sapling_spends_digest(tx)
        yield "T.3b", h.sapling_outputs_digest(tx)
    if tx.vSpendsSapling:
        yield "T.3a.i", h.sapling_spends_compact_digest(tx)
        yield "T.3a.ii", h.sapling_spends_noncompact_digest(tx)
    if tx.vOutputsSapling:
        yield "T.3b.i", h.sapling_outputs_compact_digest(tx)
        yield "T.3b.ii", h.sapling_outputs_memos_digest(tx)
        yield "T.3b.iii", h.sapling_outputs_noncompact_digest(tx)
    yield "T.4", h.orchard_digest(tx)
    if tx.vActionsOrchard:
        yield "T.4a", h.orchard_actions_compact_digest(tx.vActionsOrchard)
        yield "T.4b", h.orchard_actions_memos_digest(tx.vActionsOrchard)
        yield "T.4c", h.orchard_actions_noncompact_digest(tx.vActionsOrchard)
    yield "A.1", h.transparent_scripts_digest(tx)
    yield "A.2", h.sapling_auth_digest(tx)
    yield "A.3", h.orchard_auth_digest(tx)


def signature_nodes(tx, inputs, hash_type, txin):
    yield "S.2", h.transparent_sig_digest(tx, inputs, hash_type, txin)
    # S.2a is a literal byte. S.2 reuses T.2 when there is no signed input.
    if inputs:
        yield "S.2b", h.prevouts_sig_digest(tx, hash_type)
        yield "S.2c", h.amounts_sig_digest(inputs, hash_type)
        yield "S.2d", h.scriptpubkeys_sig_digest(inputs, hash_type)
        yield "S.2e", h.sequence_sig_digest(tx, hash_type)
        yield "S.2f", h.outputs_sig_digest(tx, hash_type, txin)
        yield "S.2g", h.txin_sig_digest(tx, txin)


def vectors():
    rows = []
    for tx, inputs, txin, _, sighashes in cases():
        txid = h.txid_digest(tx)
        for name, digest in transaction_nodes(tx):
            rows.append({"txid": txid, "name": name, "digest": digest})
        modes = [("shielded", SIGHASH_ALL, None)]
        modes.extend((f"0x{mode:02x}", mode, txin)
                     for mode, digest in sighashes.items() if digest is not None)
        for label, mode, selected in modes:
            for name, digest in signature_nodes(tx, inputs, mode, selected):
                rows.append({"txid": txid, "name": f"{label}.{name}", "digest": digest})
    return rows


def main():
    render_tv(
        render_args(), "zcash_test_vectors/zip_0244_intermediate",
        (("txid", "[u8; 32]"), ("name", "&'static str"), ("digest", "[u8; 32]")),
        vectors(),
    )


if __name__ == "__main__":
    main()
