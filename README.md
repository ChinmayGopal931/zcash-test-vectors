# Zcash Python test vectors

Code to generate test vectors for various parts of Zcash.

`zip_0244_intermediate` gives the intermediate hashes for each transaction
in `zip_0244`. Match the two by `txid`. Each `name` is a section label from
[ZIP 244](https://zips.z.cash/zip-0244). For example, `T.3a.i` is the compact
Sapling spends digest. Signature nodes use a prefix such as `shielded.S.2`
or `0x83.S.2f` for the output digest under SINGLE with ANYONECANPAY.
Only children used by the corresponding parent are included. S.1, S.3
and S.4 reuse T.1, T.3 and T.4. S.2a is a byte and has no hash.

ZIP 248 digest fixtures and their pinned specification revision are
documented in [zip_0248.md](zip_0248.md). The preserved Zakura reference and its
explicit draft adaptation are documented in [zip_0248_zakura.md](zip_0248_zakura.md).
The independent Zakura PQ corpus and its complete signing messages are documented in
[zip_0248_pq.md](zip_0248_pq.md).
`zip_0248_tx` generates complete v7 transactions using shared ZIP 248 digest helpers,
with their txid, auth digest and every signature digest, and `zip_0248_invalid`
generates v7 transactions that must be rejected; both are described at the top
of their generators.

The generated test vectors are checked into the repository:
- `test-vectors/json/`: JSON format.
- `test-vectors/rust/`: Rust format, suitable for copying into a Rust library or
  application to use from `#[cfg(test)]` code.
- `test-vectors/zcash/`: Bitcoin-flavoured JSON format (where 256-bit values are
  encoded as byte-reversed hex strings), for use in `zcashd` unit tests.

To generate the test vectors yourself (for example, to generate a larger set
after adjusting:

- Install [`poetry`](https://python-poetry.org/).
- `poetry install`
- `poetry run SCRIPT_NAME [-t json|rust|zcash]`
  - `SCRIPT_NAME` is one of the scripts listed in `pyproject.toml`.

## License

Licensed under either of

 * Apache License, Version 2.0, ([LICENSE-APACHE](LICENSE-APACHE) or http://www.apache.org/licenses/LICENSE-2.0)
 * MIT license ([LICENSE-MIT](LICENSE-MIT) or http://opensource.org/licenses/MIT)

at your option.

### Contribution

Unless you explicitly state otherwise, any contribution intentionally
submitted for inclusion in the work by you, as defined in the Apache-2.0
license, shall be dual licensed as above, without any additional terms or
conditions.
