"""Master QSS stylesheet — ALL styles defined here, never inline."""

# ─── Colour tokens ────────────────────────────────────────────────────────────
BG_PAGE       = "#F0F2F5"
BG_SIDEBAR    = "#FFFFFF"
BG_CARD       = "#FFFFFF"
BG_INPUT      = "#F8F9FB"
BG_TABLE_ALT  = "#FAFBFC"

BRAND         = "#1A56DB"
BRAND_DARK    = "#1241A8"
BRAND_LIGHT   = "#EBF0FE"
BRAND_MID     = "#3B72EF"

TEAL          = "#0694A2"
TEAL_LIGHT    = "#E5F8FA"

GREEN         = "#057A55"
GREEN_LIGHT   = "#DEF7EC"
GREEN_TEXT    = "#046C4E"
AMBER         = "#92400E"
AMBER_LIGHT   = "#FEF3C7"
AMBER_TEXT    = "#92400E"
RED           = "#9B1C1C"
RED_LIGHT     = "#FDE8E8"

TEXT_PRIMARY  = "#111928"
TEXT_BODY     = "#374151"
TEXT_SECONDARY= "#4B5563"
TEXT_MUTED    = "#9CA3AF"
TEXT_DISABLED = "#D1D5DB"

BORDER        = "#E5E7EB"
BORDER_MEDIUM = "#D1D5DB"
BORDER_FOCUS  = "#1A56DB"

# ─── Master stylesheet ────────────────────────────────────────────────────────
STYLESHEET = f"""

/* ── Global ── */
QMainWindow, QDialog, QWidget {{
    background-color: {BG_PAGE};
    color: {TEXT_BODY};
    font-family: "DM Sans", "Segoe UI", sans-serif;
    font-size: 12px;
}}

QLabel {{
    color: {TEXT_BODY};
    background: transparent;
}}

/* ── Sidebar ── */
QWidget#Sidebar {{
    background-color: {BG_SIDEBAR};
    border-right: 1px solid {BORDER};
}}

QPushButton#NavItem {{
    background: transparent;
    border: none;
    border-left: 3px solid transparent;
    border-radius: 0px;
    color: {TEXT_SECONDARY};
    font-size: 12px;
    font-family: "DM Sans", "Segoe UI", sans-serif;
    text-align: left;
    padding: 10px 16px 10px 13px;
    min-height: 38px;
}}

QPushButton#NavItem:hover {{
    background-color: {BG_PAGE};
    color: {TEXT_PRIMARY};
}}

QPushButton#NavItem:checked {{
    background-color: {BRAND_LIGHT};
    border-left: 3px solid {BRAND};
    color: {BRAND};
    font-weight: 600;
}}

/* ── Cards ── */
QFrame#Card {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px;
}}

QFrame#CardHeader {{
    background-color: {BG_CARD};
    border-bottom: 1px solid {BORDER};
    border-radius: 0px;
    padding: 0px 16px;
    min-height: 44px;
    max-height: 44px;
}}

/* ── Weight display ── */
QLabel#WeightHero {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 48px;
    font-weight: 700;
    color: {AMBER};
    background: transparent;
    letter-spacing: -1px;
}}

QLabel#WeightHero[stable="true"] {{
    color: {GREEN};
}}

QLabel#WeightHero[stable="false"] {{
    color: {AMBER};
}}

QLabel#WeightHero[overload="true"] {{
    color: {RED};
}}

QLabel#WeightUnit {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 16px;
    color: {TEXT_MUTED};
    background: transparent;
}}

QLabel#SubWeight {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 14px;
    color: {TEXT_BODY};
    background: transparent;
}}

/* ── Status chips ── */
QLabel#ChipStable {{
    background-color: {GREEN_LIGHT};
    color: {GREEN_TEXT};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 700;
    font-family: "DM Sans", sans-serif;
}}

QLabel#ChipUnstable {{
    background-color: {AMBER_LIGHT};
    color: {AMBER_TEXT};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 700;
    font-family: "DM Sans", sans-serif;
}}

QLabel#ChipOverload {{
    background-color: {RED_LIGHT};
    color: {RED};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 700;
    font-family: "DM Sans", sans-serif;
}}

QLabel#ChipComplete {{
    background-color: {GREEN_LIGHT};
    color: {GREEN_TEXT};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 600;
}}

QLabel#ChipVoid {{
    background-color: {RED_LIGHT};
    color: {RED};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 600;
}}

QLabel#ChipPending {{
    background-color: {AMBER_LIGHT};
    color: {AMBER};
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 9px;
    font-weight: 600;
}}

/* ── Buttons ── */
QPushButton#BtnPrimary {{
    background-color: {BRAND};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0 20px;
    font-size: 12px;
    font-weight: 600;
    font-family: "DM Sans", sans-serif;
    min-height: 36px;
}}

QPushButton#BtnPrimary:hover {{
    background-color: {BRAND_DARK};
}}

QPushButton#BtnPrimary:disabled {{
    background-color: {BORDER_MEDIUM};
    color: {TEXT_DISABLED};
}}

QPushButton#BtnCapture {{
    background-color: {BRAND};
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0 28px;
    font-size: 13px;
    font-weight: 700;
    font-family: "DM Sans", sans-serif;
    min-height: 46px;
    letter-spacing: 0.3px;
}}

QPushButton#BtnCapture:hover {{
    background-color: {BRAND_DARK};
}}

QPushButton#BtnCapture:disabled {{
    background-color: {BORDER_MEDIUM};
    color: {TEXT_DISABLED};
}}

QPushButton#BtnSecondary {{
    background-color: transparent;
    color: {BRAND};
    border: 1.5px solid {BRAND};
    border-radius: 8px;
    padding: 0 20px;
    font-size: 12px;
    font-weight: 600;
    font-family: "DM Sans", sans-serif;
    min-height: 36px;
}}

QPushButton#BtnSecondary:hover {{
    background-color: {BRAND_LIGHT};
}}

QPushButton#BtnSecondary:disabled {{
    border-color: {BORDER_MEDIUM};
    color: {TEXT_DISABLED};
}}

QPushButton#BtnDanger {{
    background-color: transparent;
    color: {RED};
    border: 1.5px solid {RED};
    border-radius: 8px;
    padding: 0 20px;
    font-size: 12px;
    font-weight: 600;
    min-height: 36px;
}}

QPushButton#BtnDanger:hover {{
    background-color: {RED_LIGHT};
}}

QPushButton#BtnSmall {{
    background-color: transparent;
    color: {BRAND};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 0 12px;
    font-size: 11px;
    min-height: 28px;
}}

QPushButton#BtnSmall:hover {{
    background-color: {BRAND_LIGHT};
    border-color: {BRAND};
}}

/* ── Inputs ── */
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {{
    background-color: {BG_INPUT};
    border: 1.5px solid {BORDER};
    border-radius: 8px;
    padding: 0 12px;
    min-height: 36px;
    color: {TEXT_PRIMARY};
    font-size: 12px;
    selection-background-color: {BRAND_LIGHT};
}}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QDateEdit:focus {{
    border-color: {BORDER_FOCUS};
    background-color: white;
}}

QLineEdit:disabled, QComboBox:disabled {{
    background-color: {BG_PAGE};
    color: {TEXT_MUTED};
}}

QLineEdit#PlateInput {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 13px;
    font-weight: 700;
    background-color: {BRAND_LIGHT};
    border-color: {BRAND};
    letter-spacing: 1px;
    color: {BRAND_DARK};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background: white;
    border: 1px solid {BORDER};
    border-radius: 8px;
    selection-background-color: {BRAND_LIGHT};
    color: {TEXT_BODY};
    padding: 4px;
}}

/* ── Tables ── */
QTableWidget#TableWidget {{
    background: white;
    border: 1px solid {BORDER};
    border-radius: 8px;
    gridline-color: {BORDER};
    selection-background-color: {BRAND_LIGHT};
    alternate-background-color: {BG_TABLE_ALT};
}}

QTableWidget#TableWidget::item {{
    padding: 8px 12px;
    color: {TEXT_BODY};
    border: none;
    min-height: 44px;
}}

QTableWidget#TableWidget::item:selected {{
    background-color: {BRAND_LIGHT};
    color: {TEXT_PRIMARY};
}}

QHeaderView::section {{
    background-color: {BG_PAGE};
    color: {TEXT_SECONDARY};
    font-weight: 600;
    font-size: 11px;
    padding: 8px 12px;
    border: none;
    border-bottom: 1px solid {BORDER};
    text-transform: uppercase;
    letter-spacing: 0.5px;
}}

/* ── KPI Cards ── */
QLabel#KpiValue {{
    font-family: "Inter", "DM Sans", sans-serif;
    font-size: 24px;
    font-weight: 700;
    color: {TEXT_PRIMARY};
    background: transparent;
}}

QLabel#KpiLabel {{
    font-size: 11px;
    color: {TEXT_MUTED};
    background: transparent;
}}

QLabel#KpiIcon {{
    font-size: 20px;
    background: transparent;
}}

/* ── Status bar ── */
QWidget#StatusBar {{
    background-color: {BG_SIDEBAR};
    border-top: 1px solid {BORDER};
    min-height: 32px;
    max-height: 32px;
}}

QLabel#StatusBarLabel {{
    font-size: 9px;
    color: {TEXT_SECONDARY};
    background: transparent;
    font-family: "DM Sans", sans-serif;
}}

QLabel#StatusBarClock {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 9px;
    color: {TEXT_SECONDARY};
    background: transparent;
}}

QLabel#ScaleOnline {{
    font-size: 9px;
    color: {GREEN};
    background: transparent;
    font-weight: 600;
}}

QLabel#ScaleOffline {{
    font-size: 9px;
    color: {RED};
    background: transparent;
    font-weight: 600;
}}

/* ── Page titles ── */
QLabel#PageTitle {{
    font-family: "Inter", "DM Sans", sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: {TEXT_PRIMARY};
    background: transparent;
}}

QLabel#SectionTitle {{
    font-family: "Inter", "DM Sans", sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: {TEXT_PRIMARY};
    background: transparent;
}}

QLabel#TicketNumber {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 10px;
    font-weight: 700;
    color: {BRAND};
    background: transparent;
    letter-spacing: 0.5px;
}}

/* ── Step pills ── */
QLabel#StepActive {{
    background-color: {BRAND};
    color: white;
    border-radius: 12px;
    padding: 3px 14px;
    font-size: 10px;
    font-weight: 700;
}}

QLabel#StepDone {{
    background-color: {GREEN_LIGHT};
    color: {GREEN};
    border-radius: 12px;
    padding: 3px 14px;
    font-size: 10px;
    font-weight: 600;
}}

QLabel#StepPending {{
    background-color: {BG_PAGE};
    color: {TEXT_MUTED};
    border-radius: 12px;
    padding: 3px 14px;
    font-size: 10px;
    border: 1px solid {BORDER};
}}

/* ── Ticket summary ── */
QFrame#TicketSummaryBox {{
    background-color: {GREEN_LIGHT};
    border: 1px solid {GREEN};
    border-radius: 8px;
    padding: 12px;
}}

QFrame#TicketSummaryBox QLabel {{
    background: transparent;
    color: {GREEN_TEXT};
}}

QLabel#NetHero {{
    font-family: "JetBrains Mono", "Courier New", monospace;
    font-size: 28px;
    font-weight: 700;
    color: {BRAND};
    background: transparent;
}}

/* ── Tab widget ── */
QTabWidget::pane {{
    border: 1px solid {BORDER};
    border-radius: 8px;
    background: white;
}}

QTabBar::tab {{
    background: transparent;
    color: {TEXT_SECONDARY};
    padding: 8px 20px;
    border: none;
    border-bottom: 2px solid transparent;
    font-size: 12px;
}}

QTabBar::tab:selected {{
    color: {BRAND};
    border-bottom: 2px solid {BRAND};
    font-weight: 600;
}}

QTabBar::tab:hover {{
    color: {TEXT_PRIMARY};
}}

/* ── Scrollbars ── */
QScrollBar:vertical {{
    background: {BG_PAGE};
    width: 8px;
    margin: 0;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background: {BORDER_MEDIUM};
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: {TEXT_MUTED};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background: {BG_PAGE};
    height: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:horizontal {{
    background: {BORDER_MEDIUM};
    border-radius: 4px;
    min-width: 24px;
}}

/* ── Message boxes ── */
QMessageBox {{
    background: white;
}}

QMessageBox QLabel {{
    color: {TEXT_BODY};
    font-size: 12px;
}}

/* ── Progress bar ── */
QProgressBar {{
    background: {BG_PAGE};
    border: 1px solid {BORDER};
    border-radius: 4px;
    height: 6px;
    text-align: center;
}}

QProgressBar::chunk {{
    background: {BRAND};
    border-radius: 4px;
}}

/* ── Checkbox ── */
QCheckBox {{
    color: {TEXT_BODY};
    font-size: 12px;
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1.5px solid {BORDER_MEDIUM};
    border-radius: 4px;
    background: white;
}}

QCheckBox::indicator:checked {{
    background-color: {BRAND};
    border-color: {BRAND};
}}

/* ── Login card ── */
QFrame#LoginCard {{
    background-color: white;
    border: 1px solid {BORDER};
    border-radius: 16px;
    padding: 32px;
}}

/* ── Error message ── */
QLabel#ErrorLabel {{
    background-color: {RED_LIGHT};
    color: {RED};
    border: 1px solid {RED};
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 11px;
}}

/* ── Divider ── */
QFrame#HLine {{
    color: {BORDER};
    max-height: 1px;
    background: {BORDER};
}}

/* ── Void row styling in tables ── */
QTableWidget#TableWidget QTableWidgetItem[void="true"] {{
    color: {TEXT_MUTED};
    text-decoration: line-through;
}}

/* ── Manual weight unlock area ── */
QFrame#ManualWeightBox {{
    background-color: {AMBER_LIGHT};
    border: 1px solid {AMBER};
    border-radius: 8px;
    padding: 8px;
}}

/* ── Sidebar section label ── */
QLabel#SidebarSection {{
    font-size: 9px;
    font-weight: 700;
    color: {TEXT_MUTED};
    letter-spacing: 1px;
    background: transparent;
    padding: 8px 16px 4px 16px;
    text-transform: uppercase;
}}

/* ── Company badge in sidebar ── */
QLabel#CompanyBadge {{
    font-size: 10px;
    color: {TEXT_SECONDARY};
    background: transparent;
    padding: 0 16px;
}}

/* ── Wizard header ── */
QFrame#WizardHeader {{
    background-color: {BRAND};
    border-radius: 0px;
    padding: 16px 24px;
    min-height: 72px;
    max-height: 72px;
}}

QFrame#WizardHeader QLabel {{
    color: white;
    background: transparent;
}}
"""
