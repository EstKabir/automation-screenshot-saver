_WINDOW_STYLE = """
QMainWindow, QStackedWidget, QStackedWidget > QWidget {
    background-color: #F2F6FC;
}
QMessageBox {
    background-color: #F2F6FC;
}
QLabel {
    color: #18324F;
    font-size: 14px;
}
QLabel#pageTitle {
    color: #123A66;
    font-size: 21px;
    font-weight: 700;
    padding-bottom: 8px;
    border-bottom: 3px solid #F4C542;
}
QLineEdit {
    background-color: #FFFFFF;
    color: #18324F;
    border: 1px solid #B8C9DC;
    border-radius: 7px;
    padding: 9px 11px;
    selection-background-color: #F4C542;
}
QLineEdit:focus {
    border: 2px solid #1769AA;
}
QPushButton {
    background-color: #1769AA;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 10px 16px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #0D4F8B;
}
QPushButton:pressed {
    background-color: #F4C542;
    color: #18324F;
}
QPushButton:disabled {
    background-color: #7A97B3;
    color: #FFFFFF;
}
QComboBox {
    background-color: #FFFFFF;
    color: #18324F;
    border: 1px solid #B8C9DC;
    border-radius: 7px;
    padding: 9px 11px;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #18324F;
    selection-background-color: #DDEAF7;
    selection-color: #18324F;
}
QStatusBar {
    background-color: #E5EEF8;
    color: #18324F;
}
"""
