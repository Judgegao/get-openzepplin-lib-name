# get-openzepplin-lib-name

Extract contract names from the [OpenZeppelin Contracts](https://github.com/OpenZeppelin/openzeppelin-contracts) repository.

This script:
1. Clones `openzeppelin-contracts` (latest by default, or a specified tag/branch).
2. Scans Solidity files under `openzeppelin-contracts/contracts`.
3. Parses each file with `openzeppelin-solidity-grammar-parser`.
4. Writes:
   - file-to-contract mapping
   - deduplicated contract-name set
5. Removes the cloned `openzeppelin-contracts` folder when finished.

## Requirements

- Python 3.10+
- `git` available in your shell

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run with the default upstream branch:

```bash
python main.py
```

Run with a specific OpenZeppelin tag/branch:

```bash
python main.py --version v5.0.0
```

## Configuration

You can exclude directories during traversal via `config.json`:

```json
{
  "excluded_dirs": ["token", "governance", "vendor"]
}
```

Notes:
- Exclusions are folder names, not full paths.
- If `config.json` is missing, the script uses default exclusions:
  `["token", "governance", "vendor"]`.

## Outputs

### `contract_names.txt`

Each line maps a Solidity file (relative to `contracts/`) to a contract name:

```text
access/Ownable.sol: Ownable
utils/Address.sol: Address
```

### `contract_names_set.txt`

A sorted set-style list of unique contract names:

```text
{
    "Address",
    "Ownable",
}
```

## Important Behavior

- The script currently runs `rm -rf openzeppelin-contracts` at the end.
- If you already have a local `openzeppelin-contracts` directory in this project root, back it up before running.
