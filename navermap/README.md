# Compare places on Naver Map

## Map 1.2.0 and engine API 3

Map 1.2.0 requires [budeul Browser 0.2.7 or later](https://github.com/budeul-ai/budeul-browser/releases/tag/v0.2.7) with matching CLI and daemon versions. Git, directory and direct file installs all use [plugin.json](plugin.json). Review the new `scroll` action, the provider `https://m.booking.naver.com` and the numeric business and menu path before granting access. The 1.2.0 SHA-256 is `dc82da7a4186dbf5cda8a098a26db93f06a9ba3d675bb4111a2b1d56084941d2`.

```sh
budeul-browser --json navermap search '정자역 카페' --category '카페,디저트' --limit 10
# Use an item ID returned in this workspace.
budeul-browser --json navermap detail "$first" --menu --menu-limit 1
```

- When known, pass the exact displayed category. The browser applies it locally before limiting results. If more rows are needed, the browser scrolls the results container once and verifies the same search document again. Only current, unique results get IDs. This does not traverse pages.
- `scan.observed` counts eligible unique non-ad rows before category filtering. `scan.scrolls` counts expansion moves. `scan.stop` is one of `limit`, `no_growth`, `budget`, `no_scroller`, `empty` or `reused`. A partial list cannot establish that no other places exist.
- With `menu: true`, set `menu_limit` to 1–6 (default 6). Quote `menu_source` as listed (`place`), pickup (`pickup`) or dine-in (`dine_in`). Only the displayed channel is read. Do not treat pickup prices as dine-in prices. No item link, basket or order action is invoked.
- `unsupported_provider`, `channel_unconfirmed` and `price_unconfirmed` explain missing evidence. Stop on a permission request, mismatch, sign-in or other blocking error.

## Install or update

```sh
budeul-browser plugin install navermap
budeul-browser plugin describe navermap
```

For an existing Git installation, use `budeul-browser plugin update navermap`. For a local installation that referenced a retired file, install the same package directory again. Before approving a permission change, verify the source, actions, exact origins and SHA-256 above. Use `--approve-scope <SHA256>` only after review. Open a new workspace after the grant changes.

A workspace with only search access cannot read details. Stop on `not_interactable` if an overlapping panel covers the target.

```sh
budeul-browser --json navermap search '정자역 라멘' --category '일본식라면' --limit 10
# Use two IDs from this search in the same workspace.
budeul-browser --json navermap detail "$first" "$second" --walk-from '정자역 신분당선' --menu
```

## MCP

Call `navermap_search` with a query, optional exact `category` and an optional limit from 1 to 10. Use the returned IDs for `navermap_detail`. Replace the example IDs below with two different values from the latest search.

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

For a signed mirror, publish `navermap/plugin.json` as engine API 3. Run `python3 check.py --require-visits /path/to/budeul-browser` from the repository root.
