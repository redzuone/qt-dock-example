from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QWidget,
)
from PySide6QtAds import (  # type: ignore[import-untyped]
    CDockManager,
    CDockWidget,
    DockWidgetArea,
    SideBarBottom,
    SideBarRight,
)

# Single INI file for all perspectives
_PERSPECTIVES_FILE = Path(__file__).parent / ".perspectives" / "perspectives.ini"


class MyExampleWindow(QMainWindow):
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("My Example - PySide6 + QtAds")
        self.resize(1280, 750)

        # Config flags
        CDockManager.setConfigFlag(CDockManager.OpaqueSplitterResize, True)
        CDockManager.setConfigFlag(CDockManager.XmlCompressionEnabled, False)
        CDockManager.setConfigFlag(CDockManager.FocusHighlighting, True)
        CDockManager.setAutoHideConfigFlags(CDockManager.DefaultAutoHideConfig)

        # Menu bar
        self.menu_view = self.menuBar().addMenu("View")

        # Create dock manager (parented to QMainWindow, auto-registers as central widget)
        self.dock_manager = CDockManager(self)

        # ---- Central widget ----
        central_label = QLabel(
            "Central dock/widget\n\n"
            "This is the main content area.\n"
            "Dock widgets can be dragged, docked, or floated."
        )
        central_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        central_label.setStyleSheet("font-size: 16px; color: #555;")

        central_dock = CDockWidget(self.dock_manager, "Central", self)
        central_dock.setWidget(central_label)
        central_dock.setFeature(CDockWidget.NoTab, True)
        self.dock_manager.setCentralWidget(central_dock)

        # ---- Dock 1 (top) ----
        dock1_frame = QFrame()
        dock1_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        dock1_layout = QGridLayout(dock1_frame)
        dock1_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dock1_label = QLabel("Dock 1")
        dock1_label.setStyleSheet("font-size: 18px;")
        dock1_layout.addWidget(dock1_label)

        dock1 = CDockWidget(self.dock_manager, "Dock 1", self)
        dock1.setWidget(dock1_frame)
        self.dock_manager.addDockWidget(DockWidgetArea.TopDockWidgetArea, dock1)
        self.menu_view.addAction(dock1.toggleViewAction())

        # ---- Dock 2 (left) ----
        dock2_frame = QFrame()
        dock2_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        dock2_layout = QGridLayout(dock2_frame)
        dock2_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dock2_label = QLabel("Dock 2")
        dock2_label.setStyleSheet("font-size: 18px;")
        dock2_layout.addWidget(dock2_label)

        dock2 = CDockWidget(self.dock_manager, "Dock 2", self)
        dock2.setWidget(dock2_frame)
        self.dock_manager.addDockWidget(DockWidgetArea.LeftDockWidgetArea, dock2)
        self.menu_view.addAction(dock2.toggleViewAction())

        # ---- Auto Hide 1 (right, vertical sidebar) ----
        autohide_right_frame = QFrame()
        autohide_right_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        autohide_right_layout = QGridLayout(autohide_right_frame)
        autohide_right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        autohide_right_label = QLabel("Auto hide 1\n(right)")
        autohide_right_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        autohide_right_label.setStyleSheet("font-size: 14px;")
        autohide_right_layout.addWidget(autohide_right_label)

        autohide_right = CDockWidget(self.dock_manager, "Auto Hide 1", self)
        autohide_right.setWidget(autohide_right_frame)
        right_container = self.dock_manager.addAutoHideDockWidget(
            SideBarRight, autohide_right
        )
        right_container.setSize(200)
        self.menu_view.addAction(autohide_right.toggleViewAction())

        # ---- Auto Hide 2 (bottom, horizontal) ----
        autohide_bottom_frame = QFrame()
        autohide_bottom_frame.setFrameStyle(QFrame.Shape.StyledPanel)
        autohide_bottom_layout = QGridLayout(autohide_bottom_frame)
        autohide_bottom_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        autohide_bottom_label = QLabel("Auto hide 2\n(bottom)")
        autohide_bottom_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        autohide_bottom_label.setStyleSheet("font-size: 14px;")
        autohide_bottom_layout.addWidget(autohide_bottom_label)

        autohide_bottom = CDockWidget(self.dock_manager, "Auto Hide 2", self)
        autohide_bottom.setWidget(autohide_bottom_frame)
        bottom_container = self.dock_manager.addAutoHideDockWidget(
            SideBarBottom, autohide_bottom
        )
        bottom_container.setSize(200)
        self.menu_view.addAction(autohide_bottom.toggleViewAction())

        # Separator in View menu
        self.menu_view.addSeparator()

        # ---- Perspective management in menu ----
        self._create_perspective_menu()

        # Ensure perspectives directory exists
        _PERSPECTIVES_FILE.parent.mkdir(exist_ok=True)

        # Load saved perspectives from disk
        self._load_perspectives_from_disk()

        # Save the default layout as a perspective for reset (deferred to after first paint)
        QTimer.singleShot(0, self._save_default_perspective)

    def _save_default_perspective(self) -> None:
        """Save initial layout as Default perspective after first paint."""
        self.dock_manager.addPerspective("Default")
        self._update_perspective_menu()

    # -- perspective menu -----------------------------------------------------

    def _create_perspective_menu(self) -> None:
        self.menu_perspective = self.menu_view.addMenu("Perspectives")
        self._update_perspective_menu()

        save_action = QAction("Save Perspective...", self)
        save_action.triggered.connect(self._save_perspective)
        self.menu_perspective.addAction(save_action)

        delete_action = QAction("Delete Perspective...", self)
        delete_action.triggered.connect(self._delete_perspective)
        self.menu_perspective.addAction(delete_action)

    def _get_settings(self) -> QSettings:
        """Create a QSettings object for the perspectives INI file."""
        return QSettings(str(_PERSPECTIVES_FILE), QSettings.IniFormat)

    def _load_perspectives_from_disk(self) -> None:
        """Load all saved perspectives from disk into the dock manager."""
        if not _PERSPECTIVES_FILE.exists():
            return
        settings = self._get_settings()
        self.dock_manager.loadPerspectives(settings)

    def _save_perspectives_to_disk(self) -> None:
        """Save all perspectives to disk."""
        settings = self._get_settings()
        self.dock_manager.savePerspectives(settings)
        settings.sync()

    def _update_perspective_menu(self) -> None:
        # Clear existing perspective actions (keep Save and Delete)
        keep_texts = {"Save Perspective...", "Delete Perspective..."}
        for action in self.menu_perspective.actions():
            if action.text() in keep_texts:
                continue
            self.menu_perspective.removeAction(action)

        names = self.dock_manager.perspectiveNames()
        for name in names:
            action = QAction(name, self)
            action.triggered.connect(
                lambda checked, n=name: self.dock_manager.openPerspective(n)
            )
            self.menu_perspective.addAction(action)

    def _save_perspective(self) -> None:
        name, ok = QInputDialog.getText(self, "Save Perspective", "Enter unique name:")
        if not ok or not name:
            return

        # Save current layout as a named perspective in memory
        self.dock_manager.addPerspective(name)

        # Persist all perspectives to disk
        self._save_perspectives_to_disk()

        self._update_perspective_menu()

    def _delete_perspective(self) -> None:
        names = [n for n in self.dock_manager.perspectiveNames() if n != "Default"]
        if not names:
            QMessageBox.information(
                self, "No Perspectives", "No perspectives to delete."
            )
            return

        name, ok = QInputDialog.getItem(
            self, "Delete Perspective", "Select perspective to delete:", names, 0, False
        )
        if not ok or not name:
            return

        # Remove from dock manager
        self.dock_manager.removePerspective(name)

        # Persist all perspectives to disk
        self._save_perspectives_to_disk()

        self._update_perspective_menu()

    # -- lifecycle ------------------------------------------------------------

    def closeEvent(self, event: QCloseEvent) -> None:
        # Save all perspectives before closing
        self._save_perspectives_to_disk()
        self.dock_manager.deleteLater()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyExampleWindow()
    window.show()
    sys.exit(app.exec())
