# Robot Label Bridge

**[English](README.md) | [日本語](README_ja.md)**

ロボットモデルの **joint（関節）名** と **link（リンク）名** を、共通の略称に変換するためのツールです。

URDF や各メーカー固有の名前など、バラバラな呼び方を `l_shoulder_xr` や `c_pelvis` のような統一ルールへ寄せます。LegacyMotionEditor からも利用できます。

---

## ファイル構成

この機能に必要なファイルは **3 つだけ** です。

| ファイル | 役割 |
|----------|------|
| `Robot_Label_Bridge.py` | 変換ライブラリ ＋ **Viewer**（見るだけ） |
| `Robot_Label_Bridge_Editor.py` | **Editor**（alias の編集・保存） |
| `robot_label_bridge_master.json` | 変換ルール本体（alias・link 階層など） |

> **注意:** `robot_label_bridge_master.json` は **今後も内容を修正・追加する予定** です。挙動やマッピングが変わる可能性があります。

---

## 使い方

```bash
pip install PySide6

python Robot_Label_Bridge.py          # Viewer — 検索・変換確認
python Robot_Label_Bridge_Editor.py   # Editor — alias の Target を編集
```

- **Viewer** … 読取専用。alias の検索、link 階層の参照、名前の変換プレビュー
- **Editor** … alias の Target 列を編集して JSON に保存（保存後は Viewer の Reload で反映）

---

## ライセンス

MIT License
