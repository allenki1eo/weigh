"""3-step new ticket wizard — tare capture → gross capture → print."""
from __future__ import annotations

import logging
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QCompleter, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QScrollArea, QSizePolicy,
    QStackedWidget, QVBoxLayout, QWidget,
)

from weighmaster.database.models import User
from weighmaster.i18n.translator import t
from weighmaster.services.weighing_service import (
    TicketSummary, capture_gross, capture_tare, get_ticket, WeighingError,
)
from weighmaster.ui.components.dialogs import show_error, show_info
from weighmaster.ui.components.weight_display import WeightDisplayWidget
from weighmaster.utils.helpers import format_datetime, format_weight
from weighmaster.utils.validators import validate_plate, normalise_plate

log = logging.getLogger(__name__)


class NewTicketWizard(QWidget):
    ticket_complete = pyqtSignal(int)

    def __init__(self, user: User, parent=None) -> None:
        super().__init__(parent)
        self._user = user
        self._current_weight = 0.0
        self._is_stable = False
        self._active_ticket: Optional[TicketSummary] = None
        self._commodities: list = []
        self._build_ui()
        self._load_commodities()
        self._set_step(0)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Step pills header
        header = QWidget()
        header.setFixedHeight(56)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 12, 24, 12)
        header_layout.setSpacing(12)

        title = QLabel(t("new_ticket"))
        title.setObjectName("PageTitle")
        header_layout.addWidget(title)
        header_layout.addStretch()

        self._step_pills: list[QLabel] = []
        for i, key in enumerate(["step_vehicle", "step_gross", "step_print"]):
            pill = QLabel(f"{i+1}  {t(key)}")
            pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._step_pills.append(pill)
            header_layout.addWidget(pill)

        root.addWidget(header)

        # Divider
        div = QWidget()
        div.setFixedHeight(1)
        div.setStyleSheet("background: #E5E7EB;")
        root.addWidget(div)

        # Content stack
        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_step1())
        self._stack.addWidget(self._build_step2())
        self._stack.addWidget(self._build_step3())
        root.addWidget(self._stack, 1)

    def _build_step1(self) -> QWidget:
        w = QWidget()
        outer = QVBoxLayout(w)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(0)

        row = QHBoxLayout()
        row.setSpacing(20)

        # Form (left)
        form_frame = QFrame()
        form_frame.setObjectName("Card")
        form = QVBoxLayout(form_frame)
        form.setContentsMargins(20, 16, 20, 20)
        form.setSpacing(12)

        header_lbl = QLabel(t("step_vehicle"))
        header_lbl.setObjectName("SectionTitle")
        form.addWidget(header_lbl)

        plate_lbl = QLabel(t("vehicle_plate") + " *")
        form.addWidget(plate_lbl)
        self._plate_edit = QLineEdit()
        self._plate_edit.setObjectName("PlateInput")
        self._plate_edit.setPlaceholderText("e.g. T 245 DAR")
        self._plate_edit.textChanged.connect(self._on_plate_changed)
        form.addWidget(self._plate_edit)

        driver_lbl = QLabel(t("driver_name") + " *")
        form.addWidget(driver_lbl)
        self._driver_edit = QLineEdit()
        self._driver_edit.setPlaceholderText(t("driver_name"))
        form.addWidget(self._driver_edit)

        commodity_lbl = QLabel(t("commodity") + " *")
        form.addWidget(commodity_lbl)
        self._commodity_combo = QComboBox()
        self._commodity_combo.currentIndexChanged.connect(self._on_commodity_changed)
        form.addWidget(self._commodity_combo)

        self._deduction_lbl = QLabel()
        self._deduction_lbl.setObjectName("KpiLabel")
        form.addWidget(self._deduction_lbl)

        customer_lbl = QLabel(t("customer"))
        form.addWidget(customer_lbl)
        self._customer_edit = QLineEdit()
        self._customer_edit.setPlaceholderText(t("customer"))
        form.addWidget(self._customer_edit)

        notes_lbl = QLabel(t("notes"))
        form.addWidget(notes_lbl)
        self._notes_edit = QLineEdit()
        self._notes_edit.setPlaceholderText(t("notes"))
        form.addWidget(self._notes_edit)

        self._s1_error = QLabel()
        self._s1_error.setObjectName("ErrorLabel")
        self._s1_error.hide()
        form.addWidget(self._s1_error)

        form.addStretch()
        row.addWidget(form_frame, 3)

        # Weight panel (right)
        weight_frame = QFrame()
        weight_frame.setObjectName("Card")
        wl = QVBoxLayout(weight_frame)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)

        self._s1_weight = WeightDisplayWidget(compact=True)
        wl.addWidget(self._s1_weight)

        self._s1_capture_btn = QPushButton(t("capture_tare") + "  [F5]")
        self._s1_capture_btn.setObjectName("BtnCapture")
        self._s1_capture_btn.setEnabled(False)
        self._s1_capture_btn.clicked.connect(self._do_capture_tare)
        wl.addWidget(self._s1_capture_btn)

        self._s1_wait_lbl = QLabel(t("wait_stable"))
        self._s1_wait_lbl.setObjectName("KpiLabel")
        self._s1_wait_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(self._s1_wait_lbl)

        wl.addStretch()
        row.addWidget(weight_frame, 2)

        outer.addLayout(row)
        return w

    def _build_step2(self) -> QWidget:
        w = QWidget()
        outer = QVBoxLayout(w)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(0)

        row = QHBoxLayout()
        row.setSpacing(20)

        # Tare summary (left)
        summary_frame = QFrame()
        summary_frame.setObjectName("Card")
        sl = QVBoxLayout(summary_frame)
        sl.setContentsMargins(20, 16, 20, 20)
        sl.setSpacing(8)

        header_lbl = QLabel(t("step_gross"))
        header_lbl.setObjectName("SectionTitle")
        sl.addWidget(header_lbl)

        self._s2_tare_box = QFrame()
        self._s2_tare_box.setObjectName("TicketSummaryBox")
        tare_layout = QVBoxLayout(self._s2_tare_box)
        self._s2_plate_lbl = QLabel()
        self._s2_plate_lbl.setObjectName("TicketNumber")
        self._s2_commodity_lbl = QLabel()
        self._s2_tare_lbl = QLabel()
        tare_layout.addWidget(self._s2_plate_lbl)
        tare_layout.addWidget(self._s2_commodity_lbl)
        tare_layout.addWidget(self._s2_tare_lbl)
        sl.addWidget(self._s2_tare_box)

        sl.addStretch()
        row.addWidget(summary_frame, 3)

        # Weight panel (right)
        weight_frame = QFrame()
        weight_frame.setObjectName("Card")
        wl = QVBoxLayout(weight_frame)
        wl.setContentsMargins(16, 16, 16, 16)
        wl.setSpacing(12)

        self._s2_weight = WeightDisplayWidget(compact=True)
        wl.addWidget(self._s2_weight)

        self._s2_capture_btn = QPushButton(t("capture_gross") + "  [F5]")
        self._s2_capture_btn.setObjectName("BtnCapture")
        self._s2_capture_btn.setEnabled(False)
        self._s2_capture_btn.clicked.connect(self._do_capture_gross)
        wl.addWidget(self._s2_capture_btn)

        self._s2_wait_lbl = QLabel(t("wait_stable"))
        self._s2_wait_lbl.setObjectName("KpiLabel")
        self._s2_wait_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wl.addWidget(self._s2_wait_lbl)

        wl.addStretch()
        row.addWidget(weight_frame, 2)

        outer.addLayout(row)
        return w

    def _build_step3(self) -> QWidget:
        w = QWidget()
        outer = QVBoxLayout(w)
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(16)

        header = QLabel(t("step_print"))
        header.setObjectName("PageTitle")
        outer.addWidget(header)

        # Summary box
        self._s3_summary = QFrame()
        self._s3_summary.setObjectName("Card")
        sl = QVBoxLayout(self._s3_summary)
        sl.setContentsMargins(24, 20, 24, 20)
        sl.setSpacing(8)

        self._s3_ticket_no = QLabel()
        self._s3_ticket_no.setObjectName("TicketNumber")
        self._s3_plate = QLabel()
        self._s3_plate.setObjectName("SectionTitle")
        self._s3_driver = QLabel()
        self._s3_commodity = QLabel()
        self._s3_tare = QLabel()
        self._s3_gross = QLabel()
        self._s3_deduction = QLabel()
        self._s3_net = QLabel()
        self._s3_net.setObjectName("NetHero")

        for lbl in [self._s3_ticket_no, self._s3_plate, self._s3_driver,
                    self._s3_commodity, self._s3_tare, self._s3_gross,
                    self._s3_deduction, self._s3_net]:
            sl.addWidget(lbl)

        outer.addWidget(self._s3_summary)

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self._print_btn = QPushButton(t("print_cert") + "  [Enter]")
        self._print_btn.setObjectName("BtnCapture")
        self._print_btn.clicked.connect(self._do_print)
        btn_row.addWidget(self._print_btn)

        self._save_pdf_btn = QPushButton(t("save_pdf"))
        self._save_pdf_btn.setObjectName("BtnSecondary")
        self._save_pdf_btn.clicked.connect(self._do_save_pdf)
        btn_row.addWidget(self._save_pdf_btn)

        self._new_ticket_btn = QPushButton(t("new_ticket") + "  [N]")
        self._new_ticket_btn.setObjectName("BtnSecondary")
        self._new_ticket_btn.clicked.connect(self._start_new)
        btn_row.addWidget(self._new_ticket_btn)

        outer.addLayout(btn_row)
        outer.addStretch()
        return w

    def _load_commodities(self) -> None:
        try:
            from weighmaster.database.connection import get_session
            from weighmaster.database.models import Commodity
            from weighmaster.i18n.translator import get_language

            with get_session() as session:
                self._commodities = (
                    session.query(Commodity)
                    .filter_by(is_active=True)
                    .order_by(Commodity.sort_order)
                    .all()
                )

            lang = get_language()
            self._commodity_combo.blockSignals(True)
            self._commodity_combo.clear()
            for c in self._commodities:
                name = c.name_sw if lang == "sw" else c.name_en
                display = name
                if c.deduction_kg > 0:
                    display += f" (−{c.deduction_kg:.0f} kg deduction)"
                self._commodity_combo.addItem(display, c.id)
            self._commodity_combo.blockSignals(False)
            self._on_commodity_changed()
        except Exception as exc:
            log.error("Failed to load commodities: %s", exc)

    def _on_commodity_changed(self) -> None:
        idx = self._commodity_combo.currentIndex()
        if idx < 0 or idx >= len(self._commodities):
            self._deduction_lbl.setText("")
            return
        c = self._commodities[idx]
        if c.deduction_kg > 0:
            self._deduction_lbl.setText(f"Deduction: {c.deduction_kg:.0f} kg")
        else:
            self._deduction_lbl.setText("")

    def _on_plate_changed(self, text: str) -> None:
        self._plate_edit.setText(text.upper())

    def _set_step(self, step: int) -> None:
        self._stack.setCurrentIndex(step)
        names = ["StepActive", "StepPending", "StepPending"]
        if step == 0:
            names = ["StepActive", "StepPending", "StepPending"]
        elif step == 1:
            names = ["StepDone", "StepActive", "StepPending"]
        elif step == 2:
            names = ["StepDone", "StepDone", "StepActive"]

        for pill, name in zip(self._step_pills, names):
            pill.setObjectName(name)
            pill.style().unpolish(pill)
            pill.style().polish(pill)

    def update_weight(self, weight_kg: float, is_stable: bool, status: str) -> None:
        self._current_weight = weight_kg
        self._is_stable = is_stable

        self._s1_weight.update_weight(weight_kg, is_stable, status)
        self._s2_weight.update_weight(weight_kg, is_stable, status)

        self._s1_capture_btn.setEnabled(is_stable and status != "overload")
        self._s2_capture_btn.setEnabled(is_stable and status != "overload")

        if is_stable:
            self._s1_wait_lbl.hide()
            self._s2_wait_lbl.hide()
        else:
            self._s1_wait_lbl.show()
            self._s2_wait_lbl.show()

    def _do_capture_tare(self) -> None:
        plate = self._plate_edit.text().strip()
        valid, err = validate_plate(plate)
        if not valid:
            self._s1_error.setText(err)
            self._s1_error.show()
            return

        driver = self._driver_edit.text().strip()
        if not driver:
            self._s1_error.setText(f"{t('driver_name')} is required")
            self._s1_error.show()
            return

        idx = self._commodity_combo.currentIndex()
        if idx < 0:
            self._s1_error.setText(f"{t('commodity')} is required")
            self._s1_error.show()
            return

        commodity_id = self._commodity_combo.itemData(idx)
        self._s1_error.hide()

        try:
            ticket = capture_tare(
                operator=self._user,
                vehicle_plate=normalise_plate(plate),
                driver_name=driver,
                commodity_id=commodity_id,
                company_name=self._customer_edit.text().strip(),
                weight_kg=self._current_weight,
                source="auto",
                notes=self._notes_edit.text().strip(),
            )
            self._active_ticket = ticket
            self._populate_step2(ticket)
            self._set_step(1)
        except WeighingError as exc:
            self._s1_error.setText(str(exc))
            self._s1_error.show()
        except Exception as exc:
            show_error(str(exc), parent=self)

    def _populate_step2(self, ticket: TicketSummary) -> None:
        self._s2_plate_lbl.setText(f"{ticket.ticket_number}  ·  {ticket.vehicle_plate}")
        self._s2_commodity_lbl.setText(ticket.commodity_name)
        self._s2_tare_lbl.setText(
            f"✓ Tare: {format_weight(ticket.tare_weight)} kg @ {format_datetime(ticket.tare_datetime, '%H:%M')}"
        )

    def _do_capture_gross(self) -> None:
        if self._active_ticket is None:
            return
        try:
            ticket = capture_gross(
                operator=self._user,
                ticket_id=self._active_ticket.id,
                weight_kg=self._current_weight,
                source="auto",
            )
            self._active_ticket = ticket
            self._populate_step3(ticket)
            self._set_step(2)
        except WeighingError as exc:
            show_error(str(exc), parent=self)
        except Exception as exc:
            show_error(str(exc), parent=self)

    def _populate_step3(self, ticket: TicketSummary) -> None:
        self._s3_ticket_no.setText(ticket.ticket_number)
        self._s3_plate.setText(ticket.vehicle_plate)
        self._s3_driver.setText(f"{t('driver_name')}: {ticket.driver_name}")
        self._s3_commodity.setText(f"{t('commodity')}: {ticket.commodity_name}")
        self._s3_tare.setText(f"{t('tare_weight')}: {format_weight(ticket.tare_weight)} kg @ {format_datetime(ticket.tare_datetime, '%H:%M')}")
        self._s3_gross.setText(f"{t('gross_weight')}: {format_weight(ticket.gross_weight)} kg @ {format_datetime(ticket.gross_datetime, '%H:%M')}")
        self._s3_deduction.setText(f"{t('deduction')}: {format_weight(ticket.deduction_kg)} kg")
        self._s3_net.setText(f"{t('net_weight')}: {format_weight(ticket.net_weight)} kg  ({ticket.net_weight/1000:,.3f} t)")

    def _do_print(self) -> None:
        if self._active_ticket is None:
            return
        self._generate_pdf(open_after=True)

    def _do_save_pdf(self) -> None:
        if self._active_ticket is None:
            return
        self._generate_pdf(open_after=False)

    def _generate_pdf(self, open_after: bool) -> None:
        try:
            from weighmaster.pdf.certificate import CertificateGenerator
            from weighmaster.database.connection import get_session
            from weighmaster.database.models import Company, WeighTicket
            from weighmaster.config import PDF_OUTPUT_DIR
            import os

            PDF_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            out_path = str(PDF_OUTPUT_DIR / f"{self._active_ticket.ticket_number}.pdf")

            with get_session() as session:
                company = session.query(Company).first()
                ticket_orm = session.query(WeighTicket).filter_by(id=self._active_ticket.id).first()
                gen = CertificateGenerator()
                gen.generate(ticket_orm, company, out_path)

            if open_after:
                import subprocess, sys
                if sys.platform == "win32":
                    os.startfile(out_path)
                else:
                    subprocess.Popen(["xdg-open", out_path])
            show_info(f"PDF saved: {out_path}", parent=self)
        except Exception as exc:
            show_error(str(exc), parent=self)

    def _start_new(self) -> None:
        self._active_ticket = None
        self._plate_edit.clear()
        self._driver_edit.clear()
        self._customer_edit.clear()
        self._notes_edit.clear()
        self._s1_error.hide()
        self._set_step(0)

    def open_step2(self, ticket_id: int) -> None:
        ticket = get_ticket(ticket_id)
        if ticket is None:
            return
        self._active_ticket = ticket
        self._populate_step2(ticket)
        self._set_step(1)

    def refresh(self) -> None:
        self._load_commodities()
