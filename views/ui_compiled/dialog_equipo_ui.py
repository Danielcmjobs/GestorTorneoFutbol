# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dialog_equipo.ui'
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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QDialog,
    QDialogButtonBox, QFormLayout, QLabel, QLineEdit,
    QSizePolicy, QVBoxLayout, QWidget)

class Ui_DialogEquipo(object):
    def setupUi(self, DialogEquipo):
        if not DialogEquipo.objectName():
            DialogEquipo.setObjectName(u"DialogEquipo")
        DialogEquipo.resize(420, 220)
        self.verticalLayout = QVBoxLayout(DialogEquipo)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.lblNombre = QLabel(DialogEquipo)
        self.lblNombre.setObjectName(u"lblNombre")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblNombre)

        self.txtNombre = QLineEdit(DialogEquipo)
        self.txtNombre.setObjectName(u"txtNombre")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.txtNombre)

        self.lblCurso = QLabel(DialogEquipo)
        self.lblCurso.setObjectName(u"lblCurso")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblCurso)

        self.cmbCurso = QComboBox(DialogEquipo)
        self.cmbCurso.setObjectName(u"cmbCurso")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.cmbCurso)

        self.lblColor = QLabel(DialogEquipo)
        self.lblColor.setObjectName(u"lblColor")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblColor)

        self.txtColor = QLineEdit(DialogEquipo)
        self.txtColor.setObjectName(u"txtColor")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.txtColor)

        self.lblLogo = QLabel(DialogEquipo)
        self.lblLogo.setObjectName(u"lblLogo")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblLogo)

        self.txtLogo = QLineEdit(DialogEquipo)
        self.txtLogo.setObjectName(u"txtLogo")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.txtLogo)


        self.verticalLayout.addLayout(self.formLayout)

        self.buttonBox = QDialogButtonBox(DialogEquipo)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.Ok|QDialogButtonBox.Cancel)

        self.verticalLayout.addWidget(self.buttonBox)


        self.retranslateUi(DialogEquipo)

        QMetaObject.connectSlotsByName(DialogEquipo)
    # setupUi

    def retranslateUi(self, DialogEquipo):
        DialogEquipo.setWindowTitle(QCoreApplication.translate("DialogEquipo", u"Equipo", None))
        self.lblNombre.setText(QCoreApplication.translate("DialogEquipo", u"Nombre *", None))
        self.txtNombre.setPlaceholderText(QCoreApplication.translate("DialogEquipo", u"Nombre del equipo", None))
        self.lblCurso.setText(QCoreApplication.translate("DialogEquipo", u"Curso *", None))
        self.lblColor.setText(QCoreApplication.translate("DialogEquipo", u"Color camiseta", None))
        self.txtColor.setPlaceholderText(QCoreApplication.translate("DialogEquipo", u"Opcional: color camiseta", None))
        self.lblLogo.setText(QCoreApplication.translate("DialogEquipo", u"Logo (archivo)", None))
        self.txtLogo.setPlaceholderText(QCoreApplication.translate("DialogEquipo", u"Opcional: nombre de archivo (ej: equipo.png)", None))
    # retranslateUi

