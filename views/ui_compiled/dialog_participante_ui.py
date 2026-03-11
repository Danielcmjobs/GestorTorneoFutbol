# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dialog_participante.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QDateEdit, QDialog,
    QFormLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QSizePolicy, QSpacerItem,
    QSpinBox, QStackedWidget, QTextEdit, QVBoxLayout,
    QWidget)

class Ui_DialogParticipante(object):
    def setupUi(self, DialogParticipante):
        if not DialogParticipante.objectName():
            DialogParticipante.setObjectName(u"DialogParticipante")
        DialogParticipante.resize(450, 406)
        self.verticalLayout = QVBoxLayout(DialogParticipante)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.lblTitulo = QLabel(DialogParticipante)
        self.lblTitulo.setObjectName(u"lblTitulo")
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.lblTitulo.setFont(font)
        self.lblTitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout.addWidget(self.lblTitulo)

        self.groupDatosComunes = QGroupBox(DialogParticipante)
        self.groupDatosComunes.setObjectName(u"groupDatosComunes")
        self.formLayoutComunes = QFormLayout(self.groupDatosComunes)
        self.formLayoutComunes.setObjectName(u"formLayoutComunes")
        self.lblNombre = QLabel(self.groupDatosComunes)
        self.lblNombre.setObjectName(u"lblNombre")

        self.formLayoutComunes.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblNombre)

        self.txtNombre = QLineEdit(self.groupDatosComunes)
        self.txtNombre.setObjectName(u"txtNombre")

        self.formLayoutComunes.setWidget(0, QFormLayout.ItemRole.FieldRole, self.txtNombre)

        self.lblFechaNacimiento = QLabel(self.groupDatosComunes)
        self.lblFechaNacimiento.setObjectName(u"lblFechaNacimiento")

        self.formLayoutComunes.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblFechaNacimiento)

        self.dateFechaNacimiento = QDateEdit(self.groupDatosComunes)
        self.dateFechaNacimiento.setObjectName(u"dateFechaNacimiento")
        self.dateFechaNacimiento.setCalendarPopup(True)

        self.formLayoutComunes.setWidget(1, QFormLayout.ItemRole.FieldRole, self.dateFechaNacimiento)

        self.lblCurso = QLabel(self.groupDatosComunes)
        self.lblCurso.setObjectName(u"lblCurso")

        self.formLayoutComunes.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblCurso)

        self.cmbCurso = QComboBox(self.groupDatosComunes)
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.addItem("")
        self.cmbCurso.setObjectName(u"cmbCurso")

        self.formLayoutComunes.setWidget(2, QFormLayout.ItemRole.FieldRole, self.cmbCurso)

        self.lblTipo = QLabel(self.groupDatosComunes)
        self.lblTipo.setObjectName(u"lblTipo")

        self.formLayoutComunes.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblTipo)

        self.cmbTipo = QComboBox(self.groupDatosComunes)
        self.cmbTipo.addItem("")
        self.cmbTipo.addItem("")
        self.cmbTipo.addItem("")
        self.cmbTipo.setObjectName(u"cmbTipo")

        self.formLayoutComunes.setWidget(3, QFormLayout.ItemRole.FieldRole, self.cmbTipo)


        self.verticalLayout.addWidget(self.groupDatosComunes)

        self.stackedDatosEspecificos = QStackedWidget(DialogParticipante)
        self.stackedDatosEspecificos.setObjectName(u"stackedDatosEspecificos")
        self.pageJugador = QWidget()
        self.pageJugador.setObjectName(u"pageJugador")
        self.verticalLayout_2 = QVBoxLayout(self.pageJugador)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.groupDatosJugador = QGroupBox(self.pageJugador)
        self.groupDatosJugador.setObjectName(u"groupDatosJugador")
        self.formLayoutJugador = QFormLayout(self.groupDatosJugador)
        self.formLayoutJugador.setObjectName(u"formLayoutJugador")
        self.lblPosicion = QLabel(self.groupDatosJugador)
        self.lblPosicion.setObjectName(u"lblPosicion")

        self.formLayoutJugador.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblPosicion)

        self.cmbPosicion = QComboBox(self.groupDatosJugador)
        self.cmbPosicion.addItem("")
        self.cmbPosicion.addItem("")
        self.cmbPosicion.addItem("")
        self.cmbPosicion.addItem("")
        self.cmbPosicion.addItem("")
        self.cmbPosicion.setObjectName(u"cmbPosicion")

        self.formLayoutJugador.setWidget(0, QFormLayout.ItemRole.FieldRole, self.cmbPosicion)

        self.lblGoles = QLabel(self.groupDatosJugador)
        self.lblGoles.setObjectName(u"lblGoles")

        self.formLayoutJugador.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblGoles)

        self.spinGoles = QSpinBox(self.groupDatosJugador)
        self.spinGoles.setObjectName(u"spinGoles")
        self.spinGoles.setMinimum(0)
        self.spinGoles.setMaximum(999)

        self.formLayoutJugador.setWidget(1, QFormLayout.ItemRole.FieldRole, self.spinGoles)

        self.lblTarjetasAmarillas = QLabel(self.groupDatosJugador)
        self.lblTarjetasAmarillas.setObjectName(u"lblTarjetasAmarillas")

        self.formLayoutJugador.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lblTarjetasAmarillas)

        self.spinTarjetasAmarillas = QSpinBox(self.groupDatosJugador)
        self.spinTarjetasAmarillas.setObjectName(u"spinTarjetasAmarillas")
        self.spinTarjetasAmarillas.setMinimum(0)
        self.spinTarjetasAmarillas.setMaximum(99)

        self.formLayoutJugador.setWidget(2, QFormLayout.ItemRole.FieldRole, self.spinTarjetasAmarillas)

        self.lblTarjetasRojas = QLabel(self.groupDatosJugador)
        self.lblTarjetasRojas.setObjectName(u"lblTarjetasRojas")

        self.formLayoutJugador.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lblTarjetasRojas)

        self.spinTarjetasRojas = QSpinBox(self.groupDatosJugador)
        self.spinTarjetasRojas.setObjectName(u"spinTarjetasRojas")
        self.spinTarjetasRojas.setMinimum(0)
        self.spinTarjetasRojas.setMaximum(99)

        self.formLayoutJugador.setWidget(3, QFormLayout.ItemRole.FieldRole, self.spinTarjetasRojas)


        self.verticalLayout_2.addWidget(self.groupDatosJugador)

        self.stackedDatosEspecificos.addWidget(self.pageJugador)
        self.pageArbitro = QWidget()
        self.pageArbitro.setObjectName(u"pageArbitro")
        self.verticalLayout_3 = QVBoxLayout(self.pageArbitro)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.groupDatosArbitro = QGroupBox(self.pageArbitro)
        self.groupDatosArbitro.setObjectName(u"groupDatosArbitro")
        self.formLayoutArbitro = QFormLayout(self.groupDatosArbitro)
        self.formLayoutArbitro.setObjectName(u"formLayoutArbitro")
        self.lblNivel = QLabel(self.groupDatosArbitro)
        self.lblNivel.setObjectName(u"lblNivel")

        self.formLayoutArbitro.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lblNivel)

        self.txtNivel = QLineEdit(self.groupDatosArbitro)
        self.txtNivel.setObjectName(u"txtNivel")

        self.formLayoutArbitro.setWidget(0, QFormLayout.ItemRole.FieldRole, self.txtNivel)

        self.lblObservaciones = QLabel(self.groupDatosArbitro)
        self.lblObservaciones.setObjectName(u"lblObservaciones")

        self.formLayoutArbitro.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lblObservaciones)

        self.txtObservaciones = QTextEdit(self.groupDatosArbitro)
        self.txtObservaciones.setObjectName(u"txtObservaciones")
        self.txtObservaciones.setMaximumSize(QSize(16777215, 60))

        self.formLayoutArbitro.setWidget(1, QFormLayout.ItemRole.FieldRole, self.txtObservaciones)


        self.verticalLayout_3.addWidget(self.groupDatosArbitro)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_3.addItem(self.verticalSpacer_2)

        self.stackedDatosEspecificos.addWidget(self.pageArbitro)

        self.verticalLayout.addWidget(self.stackedDatosEspecificos)

        self.verticalSpacer = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout.addItem(self.verticalSpacer)

        self.lblObligatorio = QLabel(DialogParticipante)
        self.lblObligatorio.setObjectName(u"lblObligatorio")
        

        self.verticalLayout.addWidget(self.lblObligatorio)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.btnGuardar = QPushButton(DialogParticipante)
        self.btnGuardar.setObjectName(u"btnGuardar")

        self.horizontalLayout.addWidget(self.btnGuardar)

        self.btnCancelar = QPushButton(DialogParticipante)
        self.btnCancelar.setObjectName(u"btnCancelar")

        self.horizontalLayout.addWidget(self.btnCancelar)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(DialogParticipante)

        self.stackedDatosEspecificos.setCurrentIndex(0)
        self.btnGuardar.setDefault(True)


        QMetaObject.connectSlotsByName(DialogParticipante)
    # setupUi

    def retranslateUi(self, DialogParticipante):
        DialogParticipante.setWindowTitle(QCoreApplication.translate("DialogParticipante", u"Gesti\u00f3n de Participante", None))
        self.lblTitulo.setText(QCoreApplication.translate("DialogParticipante", u"Datos del Participante", None))
        self.groupDatosComunes.setTitle(QCoreApplication.translate("DialogParticipante", u"Datos Comunes", None))
        self.lblNombre.setText(QCoreApplication.translate("DialogParticipante", u"Nombre *", None))
        self.txtNombre.setPlaceholderText(QCoreApplication.translate("DialogParticipante", u"Nombre completo", None))
        self.lblFechaNacimiento.setText(QCoreApplication.translate("DialogParticipante", u"Fecha de Nacimiento *", None))
        self.dateFechaNacimiento.setDisplayFormat(QCoreApplication.translate("DialogParticipante", u"dd/MM/yyyy", None))
        self.lblCurso.setText(QCoreApplication.translate("DialogParticipante", u"Curso *", None))
        self.cmbCurso.setItemText(0, QCoreApplication.translate("DialogParticipante", u"-- Selecciona curso --", None))
        self.cmbCurso.setItemText(1, QCoreApplication.translate("DialogParticipante", u"1\u00ba DAM", None))
        self.cmbCurso.setItemText(2, QCoreApplication.translate("DialogParticipante", u"2\u00ba DAM", None))
        self.cmbCurso.setItemText(3, QCoreApplication.translate("DialogParticipante", u"1\u00ba DAW", None))
        self.cmbCurso.setItemText(4, QCoreApplication.translate("DialogParticipante", u"2\u00ba DAW", None))
        self.cmbCurso.setItemText(5, QCoreApplication.translate("DialogParticipante", u"1\u00ba ASIR", None))
        self.cmbCurso.setItemText(6, QCoreApplication.translate("DialogParticipante", u"2\u00ba ASIR", None))

        self.lblTipo.setText(QCoreApplication.translate("DialogParticipante", u"Tipo *", None))
        self.cmbTipo.setItemText(0, QCoreApplication.translate("DialogParticipante", u"-- Selecciona tipo --", None))
        self.cmbTipo.setItemText(1, QCoreApplication.translate("DialogParticipante", u"Jugador", None))
        self.cmbTipo.setItemText(2, QCoreApplication.translate("DialogParticipante", u"\u00c1rbitro", None))

        self.groupDatosJugador.setTitle(QCoreApplication.translate("DialogParticipante", u"Datos del Jugador", None))
        self.lblPosicion.setText(QCoreApplication.translate("DialogParticipante", u"Posici\u00f3n *", None))
        self.cmbPosicion.setItemText(0, QCoreApplication.translate("DialogParticipante", u"-- Selecciona posici\u00f3n --", None))
        self.cmbPosicion.setItemText(1, QCoreApplication.translate("DialogParticipante", u"Portero", None))
        self.cmbPosicion.setItemText(2, QCoreApplication.translate("DialogParticipante", u"Defensa", None))
        self.cmbPosicion.setItemText(3, QCoreApplication.translate("DialogParticipante", u"Centrocampista", None))
        self.cmbPosicion.setItemText(4, QCoreApplication.translate("DialogParticipante", u"Delantero", None))

        self.lblGoles.setText(QCoreApplication.translate("DialogParticipante", u"Goles", None))
        self.lblTarjetasAmarillas.setText(QCoreApplication.translate("DialogParticipante", u"Tarjetas Amarillas", None))
        self.lblTarjetasRojas.setText(QCoreApplication.translate("DialogParticipante", u"Tarjetas Rojas", None))
        self.groupDatosArbitro.setTitle(QCoreApplication.translate("DialogParticipante", u"Datos del \u00c1rbitro", None))
        self.lblNivel.setText(QCoreApplication.translate("DialogParticipante", u"Nivel", None))
        self.txtNivel.setPlaceholderText(QCoreApplication.translate("DialogParticipante", u"Opcional: Regional, Nacional...", None))
        self.lblObservaciones.setText(QCoreApplication.translate("DialogParticipante", u"Observaciones", None))
        self.txtObservaciones.setPlaceholderText(QCoreApplication.translate("DialogParticipante", u"Opcional: Notas adicionales...", None))
        self.lblObligatorio.setText(QCoreApplication.translate("DialogParticipante", u"* Campos obligatorios", None))
        self.btnGuardar.setText(QCoreApplication.translate("DialogParticipante", u"Guardar", None))
        self.btnCancelar.setText(QCoreApplication.translate("DialogParticipante", u"Cancelar", None))
    # retranslateUi

