from __future__ import annotations

import sys
from typing import Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QWidget,
)
from PySide6QtAds import (  # type: ignore[import-untyped]
    CDockManager,
    CDockWidget,
    DockWidgetArea,
    SideBarBottom,
    SideBarRight,
)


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

    def _update_perspective_menu(self) -> None:
        # Clear existing perspective actions (keep Save)
        for action in self.menu_perspective.actions():
            if action.text() == "Save Perspective...":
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

        self.dock_manager.addPerspective(name)
        self._update_perspective_menu()

    # -- lifecycle ------------------------------------------------------------

    def closeEvent(self, event: QCloseEvent) -> None:
        self.dock_manager.deleteLater()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyExampleWindow()
    window.show()
    sys.exit(app.exec())
