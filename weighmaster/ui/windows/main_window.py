"""Root QMainWindow with sidebar + stacked content area."""
from __future__ import annotations

import logging

from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtWidgets import (
    QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget,
)

from weighmaster.config import WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from weighmaster.database.models import User
from weighmaster.i18n.translator import t
from weighmaster.ui.components.sidebar import CollapsibleSidebar
from weighmaster.ui.components.scale_status_bar import ScaleStatusBar

log = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, user: User, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(t("app_name"))
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self._user = user
        self._current_weight = 0.0
        self._is_stable = False
        self._scale_thread = None
        self._screens: dict[str, QWidget] = {}
        self._build_ui()
        self._navigate("dashboard")
        self._setup_shortcuts()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Main content (sidebar + stack)
        content_row = QHBoxLayout()
        content_row.setContentsMargins(0, 0, 0, 0)
        content_row.setSpacing(0)

        self._sidebar = CollapsibleSidebar(user=self._user)
        self._sidebar.nav_requested.connect(self._on_nav)
        content_row.addWidget(self._sidebar)

        self._stack = QStackedWidget()
        content_row.addWidget(self._stack, 1)
        root_layout.addLayout(content_row, 1)

        # Status bar (always visible, full width)
        self._status_bar = ScaleStatusBar(user=self._user)
        root_layout.addWidget(self._status_bar)

    def _get_screen(self, key: str) -> QWidget:
        if key not in self._screens:
            screen = self._create_screen(key)
            if screen:
                self._screens[key] = screen
                self._stack.addWidget(screen)
        return self._screens.get(key)

    def _create_screen(self, key: str) -> QWidget | None:
        if key == "dashboard":
            if self._user.role == "admin":
                from weighmaster.ui.admin.dashboard import AdminDashboard
                return AdminDashboard(user=self._user)
            from weighmaster.ui.operator.dashboard import OperatorDashboard
            s = OperatorDashboard(user=self._user)
            s.new_ticket_requested.connect(lambda: self._navigate("new_ticket"))
            s.pending_requested.connect(lambda: self._navigate("pending"))
            return s

        if key == "new_ticket":
            from weighmaster.ui.operator.new_ticket_wizard import NewTicketWizard
            s = NewTicketWizard(user=self._user)
            s.ticket_complete.connect(self._on_ticket_complete)
            return s

        if key == "pending":
            from weighmaster.ui.operator.pending_tickets import PendingTicketsScreen
            s = PendingTicketsScreen(user=self._user)
            s.open_step2.connect(self._open_step2)
            return s

        if key == "history":
            from weighmaster.ui.operator.ticket_history import TicketHistoryScreen
            return TicketHistoryScreen(user=self._user)

        if key == "users" and self._user.role == "admin":
            from weighmaster.ui.admin.user_management import UserManagementScreen
            return UserManagementScreen(user=self._user)

        if key == "reports" and self._user.role == "admin":
            from weighmaster.ui.admin.reports import ReportsScreen
            return ReportsScreen(user=self._user)

        if key == "settings" and self._user.role == "admin":
            from weighmaster.ui.admin.company_settings import CompanySettingsScreen
            return CompanySettingsScreen(user=self._user)

        if key == "audit" and self._user.role == "admin":
            from weighmaster.ui.admin.audit_log import AuditLogScreen
            return AuditLogScreen(user=self._user)

        return None

    def _navigate(self, key: str) -> None:
        if key == "logout":
            self._do_logout()
            return
        screen = self._get_screen(key)
        if screen is None:
            return
        self._stack.setCurrentWidget(screen)
        self._sidebar.set_active(key)
        self._refresh_screen(key)

    def _refresh_screen(self, key: str) -> None:
        screen = self._screens.get(key)
        if screen and hasattr(screen, "refresh"):
            screen.refresh()

        # Update pending badge
        try:
            from weighmaster.services.weighing_service import get_pending_tickets
            count = len(get_pending_tickets())
            self._sidebar.set_pending_count(count)
        except Exception:
            pass

    def _on_nav(self, key: str) -> None:
        self._navigate(key)

    def _on_ticket_complete(self, ticket_id: int) -> None:
        self._navigate("history")

    def _open_step2(self, ticket_id: int) -> None:
        key = "new_ticket"
        screen = self._get_screen(key)
        if screen and hasattr(screen, "open_step2"):
            screen.open_step2(ticket_id)
        self._navigate(key)

    def _do_logout(self) -> None:
        from weighmaster.ui.components.dialogs import ConfirmDialog
        dlg = ConfirmDialog("Are you sure you want to log out?", "Logout", self)
        if dlg.exec() == dlg.DialogCode.Accepted:
            self.close()

    def _setup_shortcuts(self) -> None:
        from PyQt6.QtGui import QShortcut, QKeySequence
        shortcuts = {
            "F1": "dashboard",
            "F2": "new_ticket",
            "F3": "pending",
            "F4": "history",
            "F6": "users",
            "F7": "reports",
            "F8": "settings",
            "F9": "audit",
        }
        for key, screen in shortcuts.items():
            sc = QShortcut(QKeySequence(key), self)
            sc.activated.connect(lambda s=screen: self._navigate(s))

    @pyqtSlot(float, bool, str)
    def on_weight_updated(self, weight_kg: float, is_stable: bool, status: str) -> None:
        self._current_weight = weight_kg
        self._is_stable = is_stable
        for screen in self._screens.values():
            if hasattr(screen, "update_weight"):
                screen.update_weight(weight_kg, is_stable, status)

    @pyqtSlot(str)
    def on_scale_connected(self, port: str) -> None:
        self._status_bar.set_connected(port)

    @pyqtSlot(str)
    def on_scale_disconnected(self, msg: str) -> None:
        self._status_bar.set_disconnected()

    def closeEvent(self, event) -> None:
        if self._scale_thread:
            self._scale_thread.stop()
        super().closeEvent(event)
