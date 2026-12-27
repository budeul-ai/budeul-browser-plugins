# Compare places on Naver Map

Use browser 0.2.3 or a newer build with place comparisons and [Map 1.1.0](plugin.v2.json). The browser selects the manifest at installation. Older browsers through 0.2.2 continue to read [Map 1.0.4](plugin.json). The plugin exposes the same two tools. A workspace with only search access cannot read details.

```sh
budeul-browser plugin install navermap
budeul-browser plugin describe navermap
```

For an existing installation, run `budeul-browser plugin update navermap`. If it requests a scope review, inspect the package digest, menu paths and directions path. An owner can approve that specific digest with `--approve-scope`. Open a new workspace after a grant changes. Check the actual input schema with `budeul-browser plugin tools navermap_detail`.

## CLI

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

For a signed mirror, distribute both manifest files as separate versions with their original engine API numbers. Test the current and compatibility files with `python3 check.py --require-visits /path/to/budeul-browser` from the repository root.
