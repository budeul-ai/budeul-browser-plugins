# Compare places on Naver Map

Use [budeul Browser 0.2.3 or later](https://github.com/budeul-ai/budeul-browser/releases/tag/v0.2.3) with [Map 1.1.1](plugin.json). All current installation methods select the same API 2 rules. A workspace with only search access cannot read details.

## Install or update

The package uses public pages on `map.naver.com` and `pcmap.place.naver.com`. Its two tools can navigate, read, fill, press and click within the declared workflow. Menu headings can contain a separate count, such as `추천 메뉴 · 3`. The change from 1.1.0 only adds heading variants. It keeps the existing origins, menu paths, walking directions path and tool names.

```sh
budeul-browser plugin install navermap
budeul-browser plugin describe navermap
```

For an existing installation, run `budeul-browser plugin update navermap`. The official Git package uses the following review rules.

| Operation | Browser 0.2.3 | Browser 0.2.4 |
| --- | --- | --- |
| Install 1.1.1 for the first time | Review the 1.1.1 digest | Built-in digest |
| Upgrade 1.1.0 to 1.1.1 | Review the 1.1.1 digest | Review the 1.1.1 digest |
| Keep the same 1.1.1 package after a browser upgrade | No new review | No new review |

When prompted, compare the full SHA-256, source and permissions with the reviewed file before repeating the same command with `--approve-scope <SHA256>`. Open a new workspace after a grant changes. Check the active schema with `budeul-browser plugin tools navermap_detail`.

The SHA-256 for Map 1.1.1 is `7c3249285ef2d45029d73c1990362c41359f146bcf9fe051370821fb0a798ff8`.

If you roll back from 1.1.1 to 1.1.0, both browser versions request another review. Verify the previous package and use its own digest with `budeul-browser plugin rollback navermap --approve-scope <SHA256>`. The previous release has a different set of heading labels.

If you previously selected a local `plugin.v2.json` file, install the updated `navermap` directory to switch to `plugin.json`. A new Git installation already uses the canonical file.

For browser 0.2.2 and earlier, keep your existing installation or pin [the last compatible revision](https://github.com/budeul-ai/budeul-browser-plugins/tree/1f3dd5efa4c7058c6c1ff48f97053540cdd2ed36/navermap) explicitly with `budeul-browser plugin install navermap --ref 1f3dd5efa4c7058c6c1ff48f97053540cdd2ed36`. These clients can only read Map 1.0.4. Upgrade the browser before installing the current rules. For a pinned install, run `budeul-browser plugin install navermap --ref HEAD` to follow future releases again.

## CLI

On macOS with browser 0.2.4, leave the current workspace selected. The plugin can read another workspace's map and wait for the place panel to move clear of the results. With 0.2.3, select the workspace running the comparison first. On either version, stop the attempt if the tool reports `not_interactable`. Never force a click through an overlapping panel.

```sh
budeul-browser --json navermap search '정자역 라멘' --limit 10
# Set first and second to item IDs from this search in the same workspace.
budeul-browser --json navermap detail "$first" "$second" --walk-from '정자역 신분당선' --menu
```

One ID still returns a single record. Use only the options you need. A comparison shares a single starting point across its routes.

## MCP

Call `navermap_search` with a query and an optional limit from 1 to 10. Use the returned IDs for `navermap_detail`. Replace the example IDs below with two different values from the latest search.

```json
{
  "item_ids": ["place_first", "place_second"],
  "walk_from": "정자역 신분당선",
  "menu": true
}
```

- Supply either `item_id` for a single record or `item_ids` for one to four records in request order. IDs expire in five minutes and cannot move between workspaces.
- `menu` asks for up to six distinct names and explicit prices in KRW. The sample does not establish the cheapest item, the full menu or current availability.
- `walk_from` accepts a place name. Select a specific line or exit for a station if possible. The result reports the actual start, destination, metres, minutes and route steps. Check `truncated` before relying on a complete itinerary. Map directions may change.
- If a requested field is unconfirmed it stays null. Check `menu_reason` and `walk_reason`. Stop on a restriction, sign-in request or mismatched place. Treat hours as displayed information and verify that the restaurant is still taking orders.

For a signed mirror, distribute `navermap/plugin.json` as engine API 2. Operators supporting older clients can also retain the previous API 1 release in their index. Run `python3 check.py --require-visits /path/to/budeul-browser` from the repository root.
