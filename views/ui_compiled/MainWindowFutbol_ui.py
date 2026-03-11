# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'MainWindowFutbol.ui'
##
## Created by: Qt User Interface Compiler version 6.10.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QLabel,
    QMainWindow, QMenu, QMenuBar, QPushButton,
    QSizePolicy, QSpacerItem, QStackedWidget, QStatusBar,
    QTabWidget, QTableView, QTextBrowser, QVBoxLayout,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        self.actionInicio = QAction(MainWindow)
        self.actionInicio.setObjectName(u"actionInicio")
        self.actionParticipantes = QAction(MainWindow)
        self.actionParticipantes.setObjectName(u"actionParticipantes")
        self.actionEquipos = QAction(MainWindow)
        self.actionEquipos.setObjectName(u"actionEquipos")
        self.actionPartidos = QAction(MainWindow)
        self.actionPartidos.setObjectName(u"actionPartidos")
        self.actionAyuda = QAction(MainWindow)
        self.actionAyuda.setObjectName(u"actionAyuda")
        self.actionCreditos = QAction(MainWindow)
        self.actionCreditos.setObjectName(u"actionCreditos")
        self.actionSalir = QAction(MainWindow)
        self.actionSalir.setObjectName(u"actionSalir")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout_3 = QHBoxLayout(self.centralwidget)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.stackedWidget = QStackedWidget(self.centralwidget)
        self.stackedWidget.setObjectName(u"stackedWidget")
        self.page_resumen = QWidget()
        self.page_resumen.setObjectName(u"page_resumen")
        self.layoutResumen = QVBoxLayout(self.page_resumen)
        self.layoutResumen.setObjectName(u"layoutResumen")
        self.lblTituloResumen = QLabel(self.page_resumen)
        self.lblTituloResumen.setObjectName(u"lblTituloResumen")
        self.lblTituloResumen.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutResumen.addWidget(self.lblTituloResumen)

        self.widgetColumnas = QWidget(self.page_resumen)
        self.widgetColumnas.setObjectName(u"widgetColumnas")
        self.layoutColumnas = QHBoxLayout(self.widgetColumnas)
        self.layoutColumnas.setObjectName(u"layoutColumnas")
        self.widgetOctavos = QWidget(self.widgetColumnas)
        self.widgetOctavos.setObjectName(u"widgetOctavos")
        self.layoutOctavos = QVBoxLayout(self.widgetOctavos)
        self.layoutOctavos.setObjectName(u"layoutOctavos")
        self.lblOctavos = QLabel(self.widgetOctavos)
        self.lblOctavos.setObjectName(u"lblOctavos")
        self.lblOctavos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutOctavos.addWidget(self.lblOctavos)

        self.lblOct1 = QLabel(self.widgetOctavos)
        self.lblOct1.setObjectName(u"lblOct1")

        self.layoutOctavos.addWidget(self.lblOct1)

        self.lblOct2 = QLabel(self.widgetOctavos)
        self.lblOct2.setObjectName(u"lblOct2")

        self.layoutOctavos.addWidget(self.lblOct2)

        self.lblOct3 = QLabel(self.widgetOctavos)
        self.lblOct3.setObjectName(u"lblOct3")

        self.layoutOctavos.addWidget(self.lblOct3)

        self.lblOct4 = QLabel(self.widgetOctavos)
        self.lblOct4.setObjectName(u"lblOct4")

        self.layoutOctavos.addWidget(self.lblOct4)

        self.lblOct5 = QLabel(self.widgetOctavos)
        self.lblOct5.setObjectName(u"lblOct5")

        self.layoutOctavos.addWidget(self.lblOct5)

        self.lblOct6 = QLabel(self.widgetOctavos)
        self.lblOct6.setObjectName(u"lblOct6")

        self.layoutOctavos.addWidget(self.lblOct6)

        self.lblOct7 = QLabel(self.widgetOctavos)
        self.lblOct7.setObjectName(u"lblOct7")

        self.layoutOctavos.addWidget(self.lblOct7)

        self.lblOct8 = QLabel(self.widgetOctavos)
        self.lblOct8.setObjectName(u"lblOct8")

        self.layoutOctavos.addWidget(self.lblOct8)

        self.layoutOctavos.setStretch(0, 1)
        self.layoutOctavos.setStretch(1, 2)
        self.layoutOctavos.setStretch(2, 2)
        self.layoutOctavos.setStretch(3, 2)
        self.layoutOctavos.setStretch(4, 2)
        self.layoutOctavos.setStretch(5, 2)
        self.layoutOctavos.setStretch(6, 2)
        self.layoutOctavos.setStretch(7, 2)
        self.layoutOctavos.setStretch(8, 2)

        self.layoutColumnas.addWidget(self.widgetOctavos)

        self.widgetCuartos = QWidget(self.widgetColumnas)
        self.widgetCuartos.setObjectName(u"widgetCuartos")
        self.layoutCuartos = QVBoxLayout(self.widgetCuartos)
        self.layoutCuartos.setObjectName(u"layoutCuartos")
        self.lblCuartos = QLabel(self.widgetCuartos)
        self.lblCuartos.setObjectName(u"lblCuartos")
        self.lblCuartos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutCuartos.addWidget(self.lblCuartos)

        self.lblCua1 = QLabel(self.widgetCuartos)
        self.lblCua1.setObjectName(u"lblCua1")

        self.layoutCuartos.addWidget(self.lblCua1)

        self.lblCua2 = QLabel(self.widgetCuartos)
        self.lblCua2.setObjectName(u"lblCua2")

        self.layoutCuartos.addWidget(self.lblCua2)

        self.lblCua3 = QLabel(self.widgetCuartos)
        self.lblCua3.setObjectName(u"lblCua3")

        self.layoutCuartos.addWidget(self.lblCua3)

        self.lblCua4 = QLabel(self.widgetCuartos)
        self.lblCua4.setObjectName(u"lblCua4")

        self.layoutCuartos.addWidget(self.lblCua4)

        self.layoutCuartos.setStretch(0, 1)
        self.layoutCuartos.setStretch(1, 4)
        self.layoutCuartos.setStretch(2, 4)
        self.layoutCuartos.setStretch(3, 4)
        self.layoutCuartos.setStretch(4, 4)

        self.layoutColumnas.addWidget(self.widgetCuartos)

        self.widgetSemifinales = QWidget(self.widgetColumnas)
        self.widgetSemifinales.setObjectName(u"widgetSemifinales")
        self.layoutSemifinales = QVBoxLayout(self.widgetSemifinales)
        self.layoutSemifinales.setObjectName(u"layoutSemifinales")
        self.lblSemifinales = QLabel(self.widgetSemifinales)
        self.lblSemifinales.setObjectName(u"lblSemifinales")
        self.lblSemifinales.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutSemifinales.addWidget(self.lblSemifinales)

        self.lblSem1 = QLabel(self.widgetSemifinales)
        self.lblSem1.setObjectName(u"lblSem1")

        self.layoutSemifinales.addWidget(self.lblSem1)

        self.lblSem2 = QLabel(self.widgetSemifinales)
        self.lblSem2.setObjectName(u"lblSem2")

        self.layoutSemifinales.addWidget(self.lblSem2)

        self.layoutSemifinales.setStretch(0, 1)
        self.layoutSemifinales.setStretch(1, 8)
        self.layoutSemifinales.setStretch(2, 8)

        self.layoutColumnas.addWidget(self.widgetSemifinales)

        self.widgetFinal = QWidget(self.widgetColumnas)
        self.widgetFinal.setObjectName(u"widgetFinal")
        self.layoutFinal = QVBoxLayout(self.widgetFinal)
        self.layoutFinal.setObjectName(u"layoutFinal")
        self.lblFinal = QLabel(self.widgetFinal)
        self.lblFinal.setObjectName(u"lblFinal")
        self.lblFinal.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutFinal.addWidget(self.lblFinal)

        self.lblFin1 = QLabel(self.widgetFinal)
        self.lblFin1.setObjectName(u"lblFin1")

        self.layoutFinal.addWidget(self.lblFin1)

        self.layoutFinal.setStretch(0, 1)
        self.layoutFinal.setStretch(1, 16)

        self.layoutColumnas.addWidget(self.widgetFinal)


        self.layoutResumen.addWidget(self.widgetColumnas)

        self.layoutResumen.setStretch(0, 1)
        self.layoutResumen.setStretch(1, 10)
        self.stackedWidget.addWidget(self.page_resumen)
        self.page_participantes = QWidget()
        self.page_participantes.setObjectName(u"page_participantes")
        self.layoutParticipantes = QVBoxLayout(self.page_participantes)
        self.layoutParticipantes.setObjectName(u"layoutParticipantes")
        self.lblTituloParticipantes = QLabel(self.page_participantes)
        self.lblTituloParticipantes.setObjectName(u"lblTituloParticipantes")
        self.lblTituloParticipantes.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutParticipantes.addWidget(self.lblTituloParticipantes)

        self.tabWidgetParticipantes = QTabWidget(self.page_participantes)
        self.tabWidgetParticipantes.setObjectName(u"tabWidgetParticipantes")
        self.tabJugadores = QWidget()
        self.tabJugadores.setObjectName(u"tabJugadores")
        self.layoutTabJugadores = QVBoxLayout(self.tabJugadores)
        self.layoutTabJugadores.setObjectName(u"layoutTabJugadores")
        self.tblJugadores = QTableView(self.tabJugadores)
        self.tblJugadores.setObjectName(u"tblJugadores")

        self.layoutTabJugadores.addWidget(self.tblJugadores)

        self.layoutBotonesJugadores = QHBoxLayout()
        self.layoutBotonesJugadores.setObjectName(u"layoutBotonesJugadores")
        self.spacerJugadoresLeft = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.layoutBotonesJugadores.addItem(self.spacerJugadoresLeft)

        self.btnAddJugador = QPushButton(self.tabJugadores)
        self.btnAddJugador.setObjectName(u"btnAddJugador")

        self.layoutBotonesJugadores.addWidget(self.btnAddJugador)

        self.btnEditJugador = QPushButton(self.tabJugadores)
        self.btnEditJugador.setObjectName(u"btnEditJugador")

        self.layoutBotonesJugadores.addWidget(self.btnEditJugador)

        self.btnDelJugador = QPushButton(self.tabJugadores)
        self.btnDelJugador.setObjectName(u"btnDelJugador")

        self.layoutBotonesJugadores.addWidget(self.btnDelJugador)


        self.layoutTabJugadores.addLayout(self.layoutBotonesJugadores)

        self.layoutTabJugadores.setStretch(0, 1)
        self.tabWidgetParticipantes.addTab(self.tabJugadores, "")
        self.tabArbitros = QWidget()
        self.tabArbitros.setObjectName(u"tabArbitros")
        self.layoutTabArbitros = QVBoxLayout(self.tabArbitros)
        self.layoutTabArbitros.setObjectName(u"layoutTabArbitros")
        self.tblArbitros = QTableView(self.tabArbitros)
        self.tblArbitros.setObjectName(u"tblArbitros")

        self.layoutTabArbitros.addWidget(self.tblArbitros)

        self.layoutBotonesArbitros = QHBoxLayout()
        self.layoutBotonesArbitros.setObjectName(u"layoutBotonesArbitros")
        self.spacerArbitrosLeft = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.layoutBotonesArbitros.addItem(self.spacerArbitrosLeft)

        self.btnAddArbitro = QPushButton(self.tabArbitros)
        self.btnAddArbitro.setObjectName(u"btnAddArbitro")

        self.layoutBotonesArbitros.addWidget(self.btnAddArbitro)

        self.btnEditArbitro = QPushButton(self.tabArbitros)
        self.btnEditArbitro.setObjectName(u"btnEditArbitro")

        self.layoutBotonesArbitros.addWidget(self.btnEditArbitro)

        self.btnDelArbitro = QPushButton(self.tabArbitros)
        self.btnDelArbitro.setObjectName(u"btnDelArbitro")

        self.layoutBotonesArbitros.addWidget(self.btnDelArbitro)


        self.layoutTabArbitros.addLayout(self.layoutBotonesArbitros)

        self.layoutTabArbitros.setStretch(0, 1)
        self.tabWidgetParticipantes.addTab(self.tabArbitros, "")

        self.layoutParticipantes.addWidget(self.tabWidgetParticipantes)

        self.layoutParticipantes.setStretch(1, 1)
        self.stackedWidget.addWidget(self.page_participantes)
        self.page_equipos = QWidget()
        self.page_equipos.setObjectName(u"page_equipos")
        self.layoutEquipos = QVBoxLayout(self.page_equipos)
        self.layoutEquipos.setObjectName(u"layoutEquipos")
        self.lblTituloEquipos = QLabel(self.page_equipos)
        self.lblTituloEquipos.setObjectName(u"lblTituloEquipos")
        self.lblTituloEquipos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutEquipos.addWidget(self.lblTituloEquipos)

        self.tblEquipos = QTableView(self.page_equipos)
        self.tblEquipos.setObjectName(u"tblEquipos")

        self.layoutEquipos.addWidget(self.tblEquipos)

        self.layoutBotonesEquipos = QHBoxLayout()
        self.layoutBotonesEquipos.setObjectName(u"layoutBotonesEquipos")
        self.spacerEquiposLeft = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.layoutBotonesEquipos.addItem(self.spacerEquiposLeft)

        self.btnAddEquipo = QPushButton(self.page_equipos)
        self.btnAddEquipo.setObjectName(u"btnAddEquipo")

        self.layoutBotonesEquipos.addWidget(self.btnAddEquipo)

        self.btnEditEquipo = QPushButton(self.page_equipos)
        self.btnEditEquipo.setObjectName(u"btnEditEquipo")

        self.layoutBotonesEquipos.addWidget(self.btnEditEquipo)

        self.btnDelEquipo = QPushButton(self.page_equipos)
        self.btnDelEquipo.setObjectName(u"btnDelEquipo")

        self.layoutBotonesEquipos.addWidget(self.btnDelEquipo)

        self.btnGestionJugadoresEquipo = QPushButton(self.page_equipos)
        self.btnGestionJugadoresEquipo.setObjectName(u"btnGestionJugadoresEquipo")

        self.layoutBotonesEquipos.addWidget(self.btnGestionJugadoresEquipo)


        self.layoutEquipos.addLayout(self.layoutBotonesEquipos)

        self.layoutEquipos.setStretch(1, 1)
        self.stackedWidget.addWidget(self.page_equipos)
        self.page_partidos = QWidget()
        self.page_partidos.setObjectName(u"page_partidos")
        self.layoutPartidos = QVBoxLayout(self.page_partidos)
        self.layoutPartidos.setObjectName(u"layoutPartidos")
        self.lblTituloPartidos = QLabel(self.page_partidos)
        self.lblTituloPartidos.setObjectName(u"lblTituloPartidos")
        self.lblTituloPartidos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutPartidos.addWidget(self.lblTituloPartidos)

        self.tblPartidos = QTableView(self.page_partidos)
        self.tblPartidos.setObjectName(u"tblPartidos")

        self.layoutPartidos.addWidget(self.tblPartidos)

        self.layoutBotonesPartidos = QHBoxLayout()
        self.layoutBotonesPartidos.setObjectName(u"layoutBotonesPartidos")
        self.spacerPartidosLeft = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.layoutBotonesPartidos.addItem(self.spacerPartidosLeft)

        self.btnAddPartido = QPushButton(self.page_partidos)
        self.btnAddPartido.setObjectName(u"btnAddPartido")

        self.layoutBotonesPartidos.addWidget(self.btnAddPartido)

        self.btnEditPartido = QPushButton(self.page_partidos)
        self.btnEditPartido.setObjectName(u"btnEditPartido")

        self.layoutBotonesPartidos.addWidget(self.btnEditPartido)

        self.btnDelPartido = QPushButton(self.page_partidos)
        self.btnDelPartido.setObjectName(u"btnDelPartido")

        self.layoutBotonesPartidos.addWidget(self.btnDelPartido)


        self.layoutPartidos.addLayout(self.layoutBotonesPartidos)

        self.layoutPartidos.setStretch(1, 1)
        self.stackedWidget.addWidget(self.page_partidos)
        self.page_ayuda = QWidget()
        self.page_ayuda.setObjectName(u"page_ayuda")
        self.layoutAyuda = QVBoxLayout(self.page_ayuda)
        self.layoutAyuda.setObjectName(u"layoutAyuda")
        self.lblTituloAyuda = QLabel(self.page_ayuda)
        self.lblTituloAyuda.setObjectName(u"lblTituloAyuda")
        self.lblTituloAyuda.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutAyuda.addWidget(self.lblTituloAyuda)

        self.txtAyuda = QTextBrowser(self.page_ayuda)
        self.txtAyuda.setObjectName(u"txtAyuda")

        self.layoutAyuda.addWidget(self.txtAyuda)

        self.layoutAyuda.setStretch(1, 1)
        self.stackedWidget.addWidget(self.page_ayuda)
        self.page_creditos = QWidget()
        self.page_creditos.setObjectName(u"page_creditos")
        self.layoutCreditos = QVBoxLayout(self.page_creditos)
        self.layoutCreditos.setObjectName(u"layoutCreditos")
        self.lblTituloCreditos = QLabel(self.page_creditos)
        self.lblTituloCreditos.setObjectName(u"lblTituloCreditos")
        self.lblTituloCreditos.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layoutCreditos.addWidget(self.lblTituloCreditos)

        self.txtCreditos = QTextBrowser(self.page_creditos)
        self.txtCreditos.setObjectName(u"txtCreditos")

        self.layoutCreditos.addWidget(self.txtCreditos)

        self.layoutCreditos.setStretch(1, 1)
        self.stackedWidget.addWidget(self.page_creditos)

        self.horizontalLayout_3.addWidget(self.stackedWidget)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 22))
        self.menuPrincipal = QMenu(self.menubar)
        self.menuPrincipal.setObjectName(u"menuPrincipal")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menuPrincipal.menuAction())
        self.menuPrincipal.addAction(self.actionInicio)
        self.menuPrincipal.addAction(self.actionParticipantes)
        self.menuPrincipal.addAction(self.actionEquipos)
        self.menuPrincipal.addAction(self.actionPartidos)
        self.menuPrincipal.addSeparator()
        self.menuPrincipal.addAction(self.actionAyuda)
        self.menuPrincipal.addAction(self.actionCreditos)
        self.menuPrincipal.addSeparator()
        self.menuPrincipal.addAction(self.actionSalir)

        self.retranslateUi(MainWindow)

        self.stackedWidget.setCurrentIndex(2)
        self.tabWidgetParticipantes.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.actionInicio.setText(QCoreApplication.translate("MainWindow", u"Inicio", None))
        self.actionParticipantes.setText(QCoreApplication.translate("MainWindow", u"Participantes", None))
        self.actionEquipos.setText(QCoreApplication.translate("MainWindow", u"Equipos", None))
        self.actionPartidos.setText(QCoreApplication.translate("MainWindow", u"Partidos", None))
        self.actionAyuda.setText(QCoreApplication.translate("MainWindow", u"Ayuda", None))
        self.actionCreditos.setText(QCoreApplication.translate("MainWindow", u"Cr\u00e9ditos", None))
        self.actionSalir.setText(QCoreApplication.translate("MainWindow", u"Salir", None))
        self.lblTituloResumen.setText(QCoreApplication.translate("MainWindow", u"Estado del Campeonato", None))
        self.lblOctavos.setText(QCoreApplication.translate("MainWindow", u"Octavos", None))
        self.lblOct1.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct2.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct3.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct4.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct5.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct6.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct7.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblOct8.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblCuartos.setText(QCoreApplication.translate("MainWindow", u"Cuartos", None))
        self.lblCua1.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblCua2.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblCua3.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblCua4.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblSemifinales.setText(QCoreApplication.translate("MainWindow", u"Semifinales", None))
        self.lblSem1.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblSem2.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblFinal.setText(QCoreApplication.translate("MainWindow", u"Final", None))
        self.lblFin1.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.lblTituloParticipantes.setText(QCoreApplication.translate("MainWindow", u"Participantes", None))
        self.btnAddJugador.setText(QCoreApplication.translate("MainWindow", u"A\u00f1adir", None))
        self.btnEditJugador.setText(QCoreApplication.translate("MainWindow", u"Editar", None))
        self.btnDelJugador.setText(QCoreApplication.translate("MainWindow", u"Eliminar", None))
        self.tabWidgetParticipantes.setTabText(self.tabWidgetParticipantes.indexOf(self.tabJugadores), QCoreApplication.translate("MainWindow", u"Jugadores", None))
        self.btnAddArbitro.setText(QCoreApplication.translate("MainWindow", u"A\u00f1adir", None))
        self.btnEditArbitro.setText(QCoreApplication.translate("MainWindow", u"Editar", None))
        self.btnDelArbitro.setText(QCoreApplication.translate("MainWindow", u"Eliminar", None))
        self.tabWidgetParticipantes.setTabText(self.tabWidgetParticipantes.indexOf(self.tabArbitros), QCoreApplication.translate("MainWindow", u"\u00c1rbitros", None))
        self.lblTituloEquipos.setText(QCoreApplication.translate("MainWindow", u"Equipos", None))
        self.btnAddEquipo.setText(QCoreApplication.translate("MainWindow", u"A\u00f1adir", None))
        self.btnEditEquipo.setText(QCoreApplication.translate("MainWindow", u"Editar", None))
        self.btnDelEquipo.setText(QCoreApplication.translate("MainWindow", u"Eliminar", None))
        self.btnGestionJugadoresEquipo.setText(QCoreApplication.translate("MainWindow", u"Gestionar jugadores", None))
        self.lblTituloPartidos.setText(QCoreApplication.translate("MainWindow", u"Partidos", None))
        self.btnAddPartido.setText(QCoreApplication.translate("MainWindow", u"A\u00f1adir", None))
        self.btnEditPartido.setText(QCoreApplication.translate("MainWindow", u"Editar", None))
        self.btnDelPartido.setText(QCoreApplication.translate("MainWindow", u"Eliminar", None))
        self.lblTituloAyuda.setText(QCoreApplication.translate("MainWindow", u"Ayuda", None))
        self.txtAyuda.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<h3 style=\" margin-top:14px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:large; font-weight:700;\">Uso de la aplicaci\u00f3n</span></h3>\n"
"<ul style=\"margin-top: 0px; margin-bottom: 0px; margin-left: 0px; margin-right: 0px; -qt-list-indent: 1;\">\n"
"<li style=\" margin-top:12px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\">Gestione jugadores y \u00e1rbitros desde la secci\u00f3n Participantes. "
                        "</li>\n"
"<li style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\">Cree equipos y asigne jugadores. </li>\n"
"<li style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\">Registre partidos y resultados. </li>\n"
"<li style=\" margin-top:0px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\">Consulte el estado del torneo en la pantalla de Inicio.</li></ul></body></html>", None))
        self.lblTituloCreditos.setText(QCoreApplication.translate("MainWindow", u"Cr\u00e9ditos", None))
        self.txtCreditos.setHtml(QCoreApplication.translate("MainWindow", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<p style=\" margin-top:12px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700;\">Aplicaci\u00f3n:</span> Gestor de Torneo de F\u00fatbol</p>\n"
"<p style=\" margin-top:12px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700;\">Autor:</span> Daniel del Campo Mu\u00f1oz</p>\n"
"<p style=\" margin-top:12px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-ind"
                        "ent:0; text-indent:0px;\"><span style=\" font-weight:700;\">Asignatura:</span> Desarrollo de Interfaces</p>\n"
"<p style=\" margin-top:12px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-weight:700;\">Tecnolog\u00edas:</span> Python, PySide6, SQLite</p></body></html>", None))
        self.menuPrincipal.setTitle(QCoreApplication.translate("MainWindow", u"Men\u00fa", None))
    # retranslateUi

