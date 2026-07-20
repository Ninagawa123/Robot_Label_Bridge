# Robot Label Bridge

**[English](README.md) | [日本語](README_ja.md)**

A tool for converting robot model **joint** and **link** names into a shared set of short canonical names.

It maps inconsistent naming—URDF names, manufacturer-specific labels, and the like—to a unified scheme such as `l_shoulder_xr` or `c_pelvis`. It can also be used from LegacyMotionEditor.

---

## File layout

You only need **three files** for this feature.

| File | Role |
|------|------|
| `Robot_Label_Bridge.py` | Conversion library + **Viewer** (read-only) |
| `Robot_Label_Bridge_Editor.py` | **Editor** (edit and save aliases) |
| `robot_label_bridge_master.json` | Conversion rules (aliases, link hierarchy, etc.) |

> **Note:** `robot_label_bridge_master.json` **will continue to be revised and extended**. Behavior and mappings may change.

---

## Usage

```bash
pip install PySide6

python Robot_Label_Bridge.py          # Viewer — search and preview conversions
python Robot_Label_Bridge_Editor.py   # Editor — edit alias Targets
```

- **Viewer** … Read-only: search aliases, browse the link hierarchy, preview name conversions
- **Editor** … Edit the Target column of aliases and save to JSON (use Reload in the Viewer after saving)

---

## License

MIT License
