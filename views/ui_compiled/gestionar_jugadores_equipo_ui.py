# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gestionar_jugadores_equipo.ui'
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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
    QHBoxLayout, QHeaderView, QLabel, QPushButton,
    QSizePolicy, QSpacerItem, QTableView, QVBoxLayout,
    QWidget)

class Ui_DialogGestionJugadoresEquipo(object):
    def setupUi(self, DialogGestionJugadoresEquipo):
        if not DialogGestionJugadoresEquipo.objectName():
            DialogGestionJugadoresEquipo.setObjectName(u"DialogGestionJugadoresEquipo")
        DialogGestionJugadoresEquipo.resize(900, 450)
        self.verticalLayout = QVBoxLayout(DialogGestionJugadoresEquipo)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.lblInfo = QLabel(DialogGestionJugadoresEquipo)
        self.lblInfo.setObjectName(u"lblInfo")
        self.lblInfo.setWordWrap(True)

        self.verticalLayout.addWidget(self.lblInfo)

        self.lblCurso = QLabel(DialogGestionJugadoresEquipo)
        self.lblCurso.setObjectName(u"lblCurso")

        self.verticalLayout.addWidget(self.lblCurso)

        self.contentLayout = QHBoxLayout()
        self.contentLayout.setObjectName(u"contentLayout")
        self.leftLayout = QVBoxLayout()
        self.leftLayout.setObjectName(u"leftLayout")
        self.lblSinEquipo = QLabel(DialogGestionJugadoresEquipo)
        self.lblSinEquipo.setObjectName(u"lblSinEquipo")

        self.leftLayout.addWidget(self.lblSinEquipo)

        self.tblSinEquipo = QTableView(DialogGestionJugadoresEquipo)
        self.tblSinEquipo.setObjectName(u"tblSinEquipo")

        self.leftLayout.addWidget(self.tblSinEquipo)


        self.contentLayout.addLayout(self.leftLayout)

        self.middleLayout = QVBoxLayout()
        self.middleLayout.setObjectName(u"middleLayout")
        self.spacerTop = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.middleLayout.addItem(self.spacerTop)

        self.btnAdd = QPushButton(DialogGestionJugadoresEquipo)
        self.btnAdd.setObjectName(u"btnAdd")

        self.middleLayout.addWidget(self.btnAdd)

        self.btnRemove = QPushButton(DialogGestionJugadoresEquipo)
        self.btnRemove.setObjectName(u"btnRemove")

        self.middleLayout.addWidget(self.btnRemove)

        self.spacerBottom = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.middleLayout.addItem(self.spacerBottom)


        self.contentLayout.addLayout(self.middleLayout)

        self.rightLayout = QVBoxLayout()
        self.rightLayout.setObjectName(u"rightLayout")
        self.lblEnEquipo = QLabel(DialogGestionJugadoresEquipo)
        self.lblEnEquipo.setObjectName(u"lblEnEquipo")

        self.rightLayout.addWidget(self.lblEnEquipo)

        self.tblEnEquipo = QTableView(DialogGestionJugadoresEquipo)
        self.tblEnEquipo.setObjectName(u"tblEnEquipo")

        self.rightLayout.addWidget(self.tblEnEquipo)


        self.contentLayout.addLayout(self.rightLayout)


        self.verticalLayout.addLayout(self.contentLayout)

        self.buttonBox = QDialogButtonBox(DialogGestionJugadoresEquipo)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setStandardButtons(QDialogButtonBox.Close)

        self.verticalLayout.addWidget(self.buttonBox)


        self.retranslateUi(DialogGestionJugadoresEquipo)

        QMetaObject.connectSlotsByName(DialogGestionJugadoresEquipo)
    # setupUi

    def retranslateUi(self, DialogGestionJugadoresEquipo):
        DialogGestionJugadoresEquipo.setWindowTitle(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"Gestionar jugadores", None))
        self.lblInfo.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"Mueve jugadores entre 'Sin equipo' y 'En el equipo'. (M\u00e1ximo 9 jugadores, 1 portero, mismo curso)", None))
        self.lblCurso.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"Curso del equipo: \u2014", None))
        self.lblSinEquipo.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"Jugadores sin equipo", None))
        self.btnAdd.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"A\u00f1adir \u2192", None))
        self.btnRemove.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"\u2190 Quitar", None))
        self.lblEnEquipo.setText(QCoreApplication.translate("DialogGestionJugadoresEquipo", u"Jugadores en el equipo", None))
    # retranslateUi

