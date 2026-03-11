# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'reloj_digital.ui'
##
## Created by: Qt User Interface Compiler version 6.10.1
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
from PySide6.QtWidgets import (QApplication, QLabel, QSizePolicy, QVBoxLayout,
    QWidget)

class Ui_RelojDigitalWidget(object):
    def setupUi(self, RelojDigitalWidget):
        if not RelojDigitalWidget.objectName():
            RelojDigitalWidget.setObjectName(u"RelojDigitalWidget")
        RelojDigitalWidget.resize(360, 140)
        self.verticalLayout = QVBoxLayout(RelojDigitalWidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.lblRelojDigital = QLabel(RelojDigitalWidget)
        self.lblRelojDigital.setObjectName(u"lblRelojDigital")
        self.lblRelojDigital.setAlignment(Qt.AlignCenter)

        self.verticalLayout.addWidget(self.lblRelojDigital)


        self.retranslateUi(RelojDigitalWidget)

        QMetaObject.connectSlotsByName(RelojDigitalWidget)
    # setupUi

    def retranslateUi(self, RelojDigitalWidget):
        self.lblRelojDigital.setText(QCoreApplication.translate("RelojDigitalWidget", u"--:--:--", None))
        pass
    # retranslateUi

