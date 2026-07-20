"""Robot Label Bridge — Master Editor

Edit alias Target values and save back to robot_label_bridge_master.json.
Use Robot_Label_Bridge.py for read-only viewing and conversion preview.

Usage:
    python Robot_Label_Bridge_Editor.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Robot_Label_Bridge import (  # noqa: E402
    COL_TARGET,
    LinkTreePanel,
    _MASTER_PATH,
    apply_fusion_dark_theme,
    build_alias_table,
    collect_alias_rows,
    fill_alias_table_row,
    master_version_label,
    normalize_search_query,
    reload_master,
)


class MasterEditor(QtWidgets.QMainWindow):
    """Editable alias table + read-only link_tree reference."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Robot Label Bridge — Editor")
        self.resize(980, 640)
        self._dirty = False
        self._rows: list[tuple[str, int]] = []

        with open(_MASTER_PATH, encoding="utf-8") as f:
            self._master = json.load(f)
        self._alias_index: dict[str, list[dict]] = self._master.get("alias_index", {})

        self._build_ui()
        self._refresh_aliases("")

    def _build_ui(self) -> None:
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        root = QtWidgets.QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        header = QtWidgets.QHBoxLayout()
        self._version_lbl = QtWidgets.QLabel(master_version_label(self._master))
        self._version_lbl.setStyleSheet("color: #9e9e9e; font-size: 11px;")
        reload_btn = QtWidgets.QPushButton("Reload")
        reload_btn.setFixedWidth(90)
        reload_btn.clicked.connect(self._reload_from_disk)
        header.addWidget(self._version_lbl, 1)
        header.addWidget(reload_btn)
        root.addLayout(header)

        tabs = QtWidgets.QTabWidget()
        root.addWidget(tabs, 1)

        # Aliases tab
        alias_page = QtWidgets.QWidget()
        alias_layout = QtWidgets.QVBoxLayout(alias_page)
        alias_layout.setContentsMargins(0, 8, 0, 0)

        search_row = QtWidgets.QHBoxLayout()
        search_row.addWidget(QtWidgets.QLabel("Search:"))
        self._edit = QtWidgets.QLineEdit()
        self._edit.setPlaceholderText(
            "e.g. shoulder / ankle_roll / HipJoint — 空欄で全件"
        )
        self._edit.setClearButtonEnabled(True)
        search_row.addWidget(self._edit, 1)
        search_row.addWidget(QtWidgets.QLabel("Entity:"))
        self._entity_filter = QtWidgets.QComboBox()
        self._entity_filter.addItems(["all", "joint", "link"])
        search_row.addWidget(self._entity_filter)
        self._count_lbl = QtWidgets.QLabel("")
        self._count_lbl.setFixedWidth(90)
        self._count_lbl.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self._count_lbl.setStyleSheet("color: #9e9e9e; font-size: 11px;")
        search_row.addWidget(self._count_lbl)
        alias_layout.addLayout(search_row)

        hint = QtWidgets.QLabel("Target 列をダブルクリックで編集できます。")
        hint.setStyleSheet("color: #9e9e9e; font-size: 11px;")
        alias_layout.addWidget(hint)

        self._table = build_alias_table(editable=True)
        alias_layout.addWidget(self._table, 1)
        tabs.addTab(alias_page, "Aliases")

        self._link_panel = LinkTreePanel()
        self._link_panel.set_link_tree(self._master.get("link_tree", {}))
        tabs.addTab(self._link_panel, "Link Tree")

        bottom = QtWidgets.QHBoxLayout()
        self._dirty_lbl = QtWidgets.QLabel("")
        self._dirty_lbl.setStyleSheet("color: #ff9800;")
        self._save_btn = QtWidgets.QPushButton("Save to JSON")
        self._save_btn.setEnabled(False)
        self._save_btn.setFixedWidth(130)
        bottom.addWidget(self._dirty_lbl, 1)
        bottom.addWidget(self._save_btn)
        root.addLayout(bottom)

        self._edit.textChanged.connect(self._refresh_aliases)
        self._entity_filter.currentTextChanged.connect(
            lambda _t: self._refresh_aliases(self._edit.text())
        )
        self._table.itemChanged.connect(self._on_item_changed)
        self._save_btn.clicked.connect(self._save)

    def _refresh_aliases(self, raw: str) -> None:
        query = normalize_search_query(raw)
        entity_filter = self._entity_filter.currentText()
        rows = collect_alias_rows(
            self._alias_index,
            query=query,
            entity_filter=entity_filter,
        )
        self._rows = [(alias_key, idx) for alias_key, idx, _entry in rows]

        self._table.blockSignals(True)
        self._table.setRowCount(len(rows))
        for row_idx, (alias_key, entry_idx, entry) in enumerate(rows):
            fill_alias_table_row(
                self._table,
                row_idx,
                alias_key,
                entry,
                editable_target=True,
                edited=bool(entry.get("_edited")),
            )
        self._table.blockSignals(False)

        count = len(rows)
        if query or entity_filter != "all":
            self._count_lbl.setText(f"{count} match{'es' if count != 1 else ''}")
        else:
            self._count_lbl.setText(f"{count} entries")

    def _on_item_changed(self, item: QtWidgets.QTableWidgetItem) -> None:
        if item.column() != COL_TARGET:
            return
        row = item.row()
        if row >= len(self._rows):
            return

        alias_key, entry_idx = self._rows[row]
        entry = self._alias_index[alias_key][entry_idx]
        new_target = item.text().strip()
        old_target = entry.get("target", "")

        if new_target == old_target:
            return
        if not new_target:
            self._table.blockSignals(True)
            item.setText(old_target)
            self._table.blockSignals(False)
            return

        entry["target"] = new_target
        entry["_edited"] = True
        self._table.blockSignals(True)
        item.setForeground(QtGui.QColor("#ff9800"))
        self._table.blockSignals(False)
        self._mark_dirty()

    def _mark_dirty(self) -> None:
        self._dirty = True
        self._dirty_lbl.setText("● 未保存の変更があります")
        self._save_btn.setEnabled(True)

    def _reload_from_disk(self) -> None:
        if self._dirty:
            ans = QtWidgets.QMessageBox.question(
                self,
                "Reload",
                "未保存の変更は破棄されます。ディスクから再読み込みしますか？",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            )
            if ans != QtWidgets.QMessageBox.Yes:
                return

        reload_master()
        with open(_MASTER_PATH, encoding="utf-8") as f:
            self._master = json.load(f)
        self._alias_index = self._master.get("alias_index", {})
        self._version_lbl.setText(master_version_label(self._master))
        self._link_panel.set_link_tree(self._master.get("link_tree", {}))
        self._dirty = False
        self._dirty_lbl.setText("")
        self._save_btn.setEnabled(False)
        self._refresh_aliases(self._edit.text())

    def _save(self) -> None:
        ans = QtWidgets.QMessageBox.question(
            self,
            "Save",
            "robot_label_bridge_master.json を上書き保存します。\nよろしいですか？",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        )
        if ans != QtWidgets.QMessageBox.Yes:
            return

        for entries in self._alias_index.values():
            for entry in entries:
                entry.pop("_edited", None)

        self._master["alias_index"] = self._alias_index
        with open(_MASTER_PATH, "w", encoding="utf-8") as f:
            json.dump(self._master, f, ensure_ascii=False)

        reload_master()
        self._dirty = False
        self._dirty_lbl.setText("✓ 保存しました（ライブラリキャッシュ更新済み）")
        self._save_btn.setEnabled(False)
        self._refresh_aliases(self._edit.text())

    def closeEvent(self, event: QtGui.QCloseEvent) -> None:
        if self._dirty:
            ans = QtWidgets.QMessageBox.question(
                self,
                "未保存の変更",
                "保存されていない変更があります。終了しますか？",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            )
            if ans != QtWidgets.QMessageBox.Yes:
                event.ignore()
                return
        event.accept()


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    apply_fusion_dark_theme(app)
    win = MasterEditor()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
