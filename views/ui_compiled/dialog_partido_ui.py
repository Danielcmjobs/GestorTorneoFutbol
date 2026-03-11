# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dialog_partido.ui'
##
## Created by: Qt User Interface Compiler version 6.10.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractButton, QApplication, QCheckBox, QComboBox,
    QDateTimeEdit, QDialog, QDialogButtonBox, QFormLayout,
    QLabel, QSizePolicy, QSpinBox, QVBoxLayout,
    QWidget)

class Ui_DialogPartido(object):
    def setupUi(self, DialogPartido):
        if not DialogPartido.objectName():
            DialogPartido.setObjectName(u"DialogPartido")
        DialogPartido.resize(520, 340)
        self.verticalLayout = QVBoxLayout(DialogPartido)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.lblRonda = QLabel(DialogPartido)
        self.lblRonda.setObjectName(u"lblRonda")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblRonda)

        self.cmbRonda = QComboBox(DialogPartido)
        self.cmbRonda.setObjectName(u"cmbRonda")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.cmbRonda)

        self.lblFechaHora = QLabel(DialogPartido)
        self.lblFechaHora.setObjectName(u"lblFechaHora")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblFechaHora)

        self.dtFechaHora = QDateTimeEdit(DialogPartido)
        self.dtFechaHora.setObjectName(u"dtFechaHora")
        self.dtFechaHora.setCalendarPopup(True)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.dtFechaHora)

        self.lblLocal = QLabel(DialogPartido)
        self.lblLocal.setObjectName(u"lblLocal")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblLocal)

        self.cmbLocal = QComboBox(DialogPartido)
        self.cmbLocal.setObjectName(u"cmbLocal")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.cmbLocal)

        self.lblVisitante = QLabel(DialogPartido)
        self.lblVisitante.setObjectName(u"lblVisitante")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblVisitante)

        self.cmbVisitante = QComboBox(DialogPartido)
        self.cmbVisitante.setObjectName(u"cmbVisitante")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.cmbVisitante)

        self.lblArbitro = QLabel(DialogPartido)
        self.lblArbitro.setObjectName(u"lblArbitro")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.lblArbitro)

        self.cmbArbitro = QComboBox(DialogPartido)
        self.cmbArbitro.setObjectName(u"cmbArbitro")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.cmbArbitro)

        self.lblGolesLocal = QLabel(DialogPartido)
        self.lblGolesLocal.setObjectName(u"lblGolesLocal")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.LabelRole, self.lblGolesLocal)

        self.spGolesLocal = QSpinBox(DialogPartido)
        self.spGolesLocal.setObjectName(u"spGolesLocal")
        self.spGolesLocal.setMinimum(0)
        self.spGolesLocal.setMaximum(99)

        self.formLayout.setWidget(5, QFormLayout.ItemRole.FieldRole, self.spGolesLocal)

        self.lblGolesVisitante = QLabel(DialogPartido)
        self.lblGolesVisitante.setObjectName(u"lblGolesVisitante")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.LabelRole, self.lblGolesVisitante)

        self.spGolesVisitante = QSpinBox(DialogPartido)
        self.spGolesVisitante.setObjectName(u"spGolesVisitante")
        self.spGolesVisitante.setMinimum(0)
        self.spGolesVisitante.setMaximum(99)

        self.formLayout.setWidget(6, QFormLayout.ItemRole.FieldRole, self.spGolesVisitante)

        self.lblJugado = QLabel(DialogPartido)
        self.lblJugado.setObjectName(u"lblJugado")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.LabelRole, self.lblJugado)

        self.chkJugado = QCheckBox(DialogPartido)
        self.chkJugado.setObjectName(u"chkJugado")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.FieldRole, self.chkJugado)


        self.verticalLayout.addLayout(self.formLayout)

        self.buttonBox = QDialogButtonBox(DialogPartido)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.Ok|QDialogButtonBox.Cancel)

        self.verticalLayout.addWidget(self.buttonBox)


        self.retranslateUi(DialogPartido)

        QMetaObject.connectSlotsByName(DialogPartido)
    # setupUi

    def retranslateUi(self, DialogPartido):
        DialogPartido.setWindowTitle(QCoreApplication.translate("DialogPartido", u"Partido", None))
        self.lblRonda.setText(QCoreApplication.translate("DialogPartido", u"Ronda *", None))
        self.lblFechaHora.setText(QCoreApplication.translate("DialogPartido", u"Fecha/Hora *", None))
        self.dtFechaHora.setDisplayFormat(QCoreApplication.translate("DialogPartido", u"dd/MM/yyyy HH:mm", None))
        self.lblLocal.setText(QCoreApplication.translate("DialogPartido", u"Equipo local *", None))
        self.lblVisitante.setText(QCoreApplication.translate("DialogPartido", u"Equipo visitante *", None))
        self.lblArbitro.setText(QCoreApplication.translate("DialogPartido", u"\u00c1rbitro *", None))
        self.lblGolesLocal.setText(QCoreApplication.translate("DialogPartido", u"Goles local", None))
        self.lblGolesVisitante.setText(QCoreApplication.translate("DialogPartido", u"Goles visitante", None))
        self.lblJugado.setText(QCoreApplication.translate("DialogPartido", u"Jugado", None))
        self.chkJugado.setText(QCoreApplication.translate("DialogPartido", u"S\u00ed", None))
    # retranslateUi

