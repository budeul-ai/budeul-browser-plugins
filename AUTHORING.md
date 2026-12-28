# Publish a private plugin

Start with [examples/erp](examples/erp) and [budeul Browser v0.2.0 or later](https://github.com/budeul-ai/budeul-browser/releases/tag/v0.2.0). The browser does not need your source repository at build time. The machine installing the plugin needs read access. A repository can hold a single `plugin.json` at its root or many independent packages in subdirectories.

## 1. Describe your site

Copy the ERP directory into a repository you control. Replace `https://erp.example.com` in the manifest and action files with the exact HTTPS origin of your application. Inspect the page with `budeul-browser snapshot` and use stable accessible roles and names for each step.

```text
internal/erp/
├── plugin.json
└── actions/
    ├── search_orders.json
    └── get_order.json
```

Your [manifest](examples/erp/plugin.json) declares the package ID, version, permissions, input schemas and tools. Each tool can include `steps` inline or reference one `actions/*.json` file. Only regular files below the package root are supported. Keep the manifest and actions within 64 KiB in total.

| Property | Contract |
| --- | --- |
| `engine_api` | Use `1`. |
| `id` | Start with a lowercase ASCII letter. Use lowercase letters, digits and single hyphens, up to 31 bytes. |
| `version` | Stable `MAJOR.MINOR.PATCH`. Publish changed bytes at a new version. |
| `permissions.session` | Use `authenticated` for regular profiles only. A `public` tool works without signing in and can also run in a visitor profile. Both use the existing login in a regular profile. |
| `permissions.origins` | Exact HTTPS origins, including any non-default port. Omit trailing slashes, credentials and wildcard hosts. |
| `permissions.actions` | Grant only the required subset of `navigate`, `read`, `fill`, `click`, `select` and `press`. |
| `tools[].name` | Up to 31 bytes with lowercase letters, digits and single underscores. ID `acme-erp` plus `get_order` exports `acme_erp_get_order`. |
| `tools[].inputSchema` | Closed object with up to 16 string, integer or boolean properties. Supports required fields, defaults, enum choices, string length and integer bounds. |

Each of up to 32 tools uses 2–20 steps. Start with `goto` and finish with one `extract`. See [search](examples/erp/actions/search_orders.json) and [detail](examples/erp/actions/get_order.json).

| Step | Behavior |
| --- | --- |
| `goto` | Open a fixed URL on an allowed origin. Use a separate `query` object for parameters. |
| `fill` or `select` | Locate one control by exact `role` and `name`. Set `value` to a constant or a whole parameter such as `${query}`. |
| `click` | Click one exact role and name. The browser checks the link, document, form and approval policy again. |
| `press` | Send `Enter` only when the specified control has focus. |
| `wait` | Observe until an exact role and name is present. Only reads are retried. |
| `extract` | Match one labelled table, grid or container by role and name. Map JSON keys to column headers or field captions in `fields`. Optional `path` and `query` check the result address. Table results use `items` and `truncated` with a default limit of 20 and maximum of 100. Labelled containers return `fields`. |

Variables occupy a whole input value or query value. Referenced parameters need to be required or have defaults. Never supply passwords, tokens, payment data or cookies as arguments. The engine reads the top document and stops on ambiguous targets, login prompts and unexpected popups. An approval request stops the operation. Review the current page before continuing.

## 2. Check and distribute

Validate before committing. For local iteration install the directory. Use a separate test environment or uninstall that local copy before switching the same package ID to a Git source.

```sh
budeul-browser plugin check ./internal/erp
budeul-browser plugin install ./internal/erp
```

After your team publishes the package, users can install it without forking the browser or registering in a public catalog.

```sh
budeul-browser plugin install git+ssh://git@git.example.com/platform/browser-plugins.git \
  --package internal/erp --ref v1.0.0
budeul-browser plugin inspect acme-erp
```

Use a previously verified SSH host key and an SSH agent or an HTTPS credential helper. Never embed access tokens in a URL. The installer reads Git blobs without checkout, submodules or install scripts. For a new version on a pinned tag, install from the same repository path with a new `--ref`. For a branch, run `plugin update acme-erp`. Bump the version whenever the package changes. If access expands, check the package and use `--approve-scope <SHA256>` only for the reviewed digest. The expanded permissions apply to new conversations.

### Offline deployment

To carry a reviewed multi-file package to an offline system, use the browser's packer. It validates and bundles the action files into a single JSON file. An existing output file is never overwritten. Distribute the SHA-256 separately through a trusted channel. On the destination, compare the digest from `plugin check` before installation.

```sh
budeul-browser plugin pack ./internal/erp --out ./acme-erp.json
budeul-browser plugin check ./acme-erp.json
budeul-browser plugin install ./acme-erp.json
```

The local copy and the Git source are separate installation sources. For an operator-managed signed registry, follow the [mirror instructions](https://github.com/budeul-ai/budeul-browser/blob/v0.2.0/plugins/README.md).

## 3. Use the plugin in a new conversation

Start a new conversation to pick up newly installed tools. A workspace keeps its own tabs and result IDs. All workspaces in one profile share cookies and site storage. For manual testing, start the desktop app and use a company profile with a user-managed login. For a new profile, run `budeul-browser-desktop create company` once and complete the sign-in yourself. An `authenticated` plugin does not sign in on your behalf.

```sh
ws=$(budeul-browser --profile company workspace ensure --thread-id orders-demo)
budeul-browser --profile company workspace open "$ws"
budeul-browser --profile company --workspace "$ws" plugin tools acme_erp_search_orders
budeul-browser --profile company --workspace "$ws" --json plugin run acme_erp_search_orders \
  --args '{"query":"김예시"}'
budeul-browser --profile company --workspace "$ws" mcp
```

Both MCP transports publish the declared arguments as `inputSchema` and the projected result fields as `outputSchema`. To limit a new named workspace, pass `--tools acme_erp_search_orders` for one tool, `--plugins acme-erp` for one package or `--tools none` to omit plugins. Regular workspaces keep the five basic browser tools. Use separate profiles for different accounts and apply appropriate network controls.

Private IP destinations are denied by default. For an internal HTTPS service, the administrator also sets `BUDEUL_BROWSER_INTRANET_ORIGINS` to a comma-separated list of exact origins before starting the profile daemon. Only the intersection with the granted authenticated packages is added to that workspace's document policy. This applies to ordinary browser actions in that workspace until it is closed. It never overrides the surrounding firewall, DNS or TLS trust configuration. Origin checks govern browser actions and inspected documents, not every network request a page may initiate.

## API 3 search bindings

Publish a single `plugin.json` at the package root. Set `engine_api` to `3` for the following features. Increment the package version whenever you change the file. Git and directory installs both read that manifest.

- Set `search.scroll_limit` to 1–3 for a bounded scroll inside the ancestor shared by result rows. The same rule works with place and product bindings. The optional category filter is specific to places. Omit this permission to keep the existing list behavior.
- A place package with visit rules may add `visit.order_menu`. See [the sample](navermap/plugin.json). Declare the exact provider origin, one path with numeric `{store}` and `{id}`, allowed query keys, channel and price labels. Only the menu tab from a verified home can open it. Links under that menu are evidence only. Changes to the provider require a scope review.
