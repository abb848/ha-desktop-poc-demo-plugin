# HA Desktop POC demo plugin: Quick toggle

A demo plugin for [HA Desktop POC](https://github.com/abb848/ha-desktop-poc), written in Python and compiled to a
WebAssembly component with [componentize-py](https://github.com/bytecodealliance/componentize-py).

It has one setting, the entity to use, and adds a page to the HA Desktop window with the entity's state and a toggle.
It is the first step towards a widgets plugin: `src/quick_toggle/widgets.py` has a small `Widget` base class with
one widget type (`EntityToggle`), so more entities and widget types can be added later.

## Install it in HA Desktop

1. Open HA Desktop, go to **Plugins**, and paste `https://github.com/abb848/ha-desktop-poc-demo-plugin`.
2. Check the permissions and press **Approve and install**.
3. Under **Installed**, choose the entity in the plugin's settings and save. The **Quick toggle** page appears in the
   sidebar.

The plugin asks for:

| Permission | Meaning |
|---|---|
| `ha.read:$entity` | Read the state of the entity you choose in its settings |
| `ha.call:homeassistant.toggle@$entity` | Run `homeassistant.toggle` on that entity only |
| `ha.events:state_changed` | Be told when that entity changes |
| `ui.pages` | Add a page to the HA Desktop window |

It runs in a sandbox: it can't see your Home Assistant token or address, your files, or the network.

## Repository layout

```
ha-desktop-plugins.json   the manifest HA Desktop reads (a list, so one repo can hold several plugins)
wit/plugin.wit            the plugin API, copied from ha-desktop-poc/wit (version 0.2.0)
src/app.py                entry point: registers the `guest` implementation
src/quick_toggle/         the plugin
build.py                  builds dist/demo_quick_toggle.wasm and writes its sha256 into the manifest
```

The `.wasm` is not committed. It is attached to the GitHub release named in the manifest (`release_tag`), and HA
Desktop checks it against the manifest's `sha256` before installing.

## Build

Python 3.10 or later.

```sh
python -m venv .venv
.venv/bin/pip install componentize-py        # Windows: .venv\Scripts\pip install componentize-py
.venv/bin/python build.py                    # Windows: .venv\Scripts\python build.py
```

To publish a version: bump `version` in `ha-desktop-plugins.json`, run `build.py`, commit the manifest, then create a
release with the tag `v<version>` and attach `dist/demo_quick_toggle.wasm`.

## Writing plugins in Python: notes from the POC

- The plugin is a class registered with `@guest`; host functions are plain functions in
  `wit.imports.ha_desktop.plugin_v0_2.host`. WIT `result` errors arrive as `componentize_py_types.Err` exceptions,
  and WIT variants are separate classes (`Event_StateChanged`, `Widget_Toggle`...) with a `.value`.
- The component bundles a Python interpreter: about 17 MB, against 65 KB for a similar Rust plugin.
- Only pure-Python dependencies work, and they are bundled at build time. Anything that needs files, the network or
  native extensions won't run in the sandbox.
- There is no way to run the plugin outside HA Desktop yet; a test harness with a fake host would help plugin authors.

## Licence

MIT
