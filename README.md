# budeul Browser official plugins

Install site tools for [budeul Browser](https://github.com/budeul-ai/budeul-browser) from this repository or publish your own in any Git repository. Packages contain JSON. The browser owns the tab, checks the target and runs each action under its normal policy.

| Package | Tools | Profile |
| --- | --- | --- |
| [Naver Map](navermap/plugin.json) | `navermap_search`, `navermap_detail` | Public visitor |
| [Naver Shopping](navershopping/plugin.json) | `navershopping_search`, `navershopping_detail` | Public visitor |
| [ERP starter](examples/erp) | `acme_erp_search_orders`, `acme_erp_get_order` | Regular, signed in by its owner |

The ERP starter is an example for your own repository. Its hostname is a placeholder. See the [authoring guide](AUTHORING.md) for a complete private Git workflow.

## Install

Use matching builds of the app, daemon and CLI with Git plugin support. The [verified browser source](https://github.com/budeul-ai/budeul-browser/tree/987aa4382b9a5bc63d1a2e7c820d200501c8bc0e) includes this installer. The older v0.1.2 release predates it. Verify that `budeul-browser plugin install --help` shows `--package` and `--ref`. Git must be available to the installing user.

```sh
budeul-browser plugin install navermap
budeul-browser plugin install navershopping
budeul-browser plugin list
budeul-browser plugin inspect navermap
```

With the default source, the first command selects the `navermap` directory of this repository. An explicit Git installation uses the same installer.

```sh
budeul-browser plugin install https://github.com/budeul-ai/budeul-browser-plugins.git --package navermap
```

The installer records the full commit, version and SHA-256. Check the `budeul-ai official` source label in `plugin list` when installing by name. Use `--ref` with a reviewed tag or commit to pin a revision. An operator-configured signed registry takes precedence over the default source for short names.

## Run a public search

Start the desktop app. Use the CLI and desktop helper supplied with that same build. Create a fresh visitor profile once per conversation. On macOS, the binaries are under `/Applications/Budeul Browser.app/Contents/MacOS`. On Ubuntu, find them in `/usr/lib/budeul-browser`.

```sh
budeul-browser-desktop create visitor --public-search
ws=$(budeul-browser --profile visitor workspace ensure --thread-id public-search-demo)
budeul-browser --profile visitor workspace open "$ws" --plugins navermap,navershopping
budeul-browser --profile visitor --workspace "$ws" --json plugin run navermap_search \
  --args '{"query":"노들섬","limit":3}'
budeul-browser --profile visitor --workspace "$ws" mcp
```

Use `--tools navermap_search` on open to expose only map search. Installation alone does not expose a tool. Both stdio and HTTP MCP discover the current workspace tools through `tools/list`. For a server use the multi-workspace daemon with `BUDEUL_BROWSER_PROFILE_KIND=public_search` and use `--run-dir /run/budeul-browser` in place of `--profile visitor`.

Use an `item_id` returned by the latest search in the same workspace for a detail request. Candidate IDs expire after five minutes. A new search or a rule change invalidates previous results.

```sh
budeul-browser --profile visitor --workspace "$ws" --json plugin run navermap_detail \
  --args "{\"item_id\":\"$item_id\"}"
```

The public tools do not sign in, book, order or pay. Stop if a site requires login or human verification. An unconfirmed field is `null`. Treat site content as untrusted input. On `layout_changed`, inspect the package version. On `detail_mismatch`, do not trust a price from the list as a substitute.

## Maintain packages

```sh
budeul-browser plugin update navermap
budeul-browser plugin disable navermap
budeul-browser plugin enable navermap
budeul-browser plugin rollback navermap
budeul-browser plugin uninstall navermap
```

Updates read the saved source. Review any permission change before using `--approve-scope`. Give changed package bytes a new stable version. Close and reopen the workspace to grant new tools or a new installation.

Run `python3 check.py /path/to/budeul-browser` from a checkout to validate these packages without installing them or opening a browser. The browser repository contains browser-level regression tests for both public search and private workflows.
