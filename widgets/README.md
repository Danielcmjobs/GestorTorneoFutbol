# RelojDigital (PySide6) — Componente reutilizable

Este README documenta **exclusivamente** el componente `RelojDigital` para poder evaluarlo de forma autónoma (según el enunciado: propiedades públicas, señales, temporizador/cronómetro, alarma, traducciones y ejecutable separado).

## 1) Ubicación de archivos

- Componente (lógica + widget): `widgets/reloj_digital.py`
- UI de Qt Designer: `widgets/ui/reloj_digital.ui`
- UI compilada (generada): `widgets/ui_compiled/reloj_digital_ui.py`
- Demo standalone del componente: `demo_reloj.py`
- Build EXE standalone (onefile): `build_reloj_onefile.bat` → `dist/RelojDigital.exe`

## 2) Qué es y qué hace

`RelojDigital` es un `QWidget` reutilizable con 2 modos principales:

- **Reloj (CLOCK)**
  - Muestra la hora actual.
  - Permite formato **12/24h**.
  - Permite configurar una **alarma** (hora/minuto + mensaje).

- **Temporizador / Cronómetro (TIMER)**
  - Cuenta **regresiva** (temporizador) o **progresiva** (cronómetro) según dirección.
  - Control por métodos: iniciar / pausar / reset.
  - Emite señal al finalizar.

El widget es **autónomo**: no depende de BD, ni controladores de la app del torneo. Se integra únicamente mediante API pública (propiedades/métodos/señales).

## 3) API pública para evaluación

### 3.1 Enums

Definidos en `widgets/reloj_digital.py`:

- `RelojDigital.Mode`:
  - `CLOCK`
  - `TIMER`

- `RelojDigital.TimerDirection`:
  - `COUNT_UP` (cronómetro)
  - `COUNT_DOWN` (temporizador)

### 3.2 Propiedades (Qt Property)

Expuestas como propiedades públicas (Qt) para cumplir el criterio de “propiedades públicas”.

- `mode` (int): modo actual (CLOCK/TIMER)
- `timerDirection` (int): dirección del temporizador (COUNT_UP/COUNT_DOWN)
- `use24HourFormat` (bool): formato 24h en modo reloj
- `alarmEnabled` (bool)
- `alarmHour` (int)
- `alarmMinute` (int)
- `alarmMessage` (str)
- `durationSeconds` (int): duración/configuración del temporizador

### 3.3 Métodos públicos (control)

- `start()`
- `pause()`
- `reset()`

Compatibilidad (API “antigua” por strings, útil para integración rápida):
- `set_mode("reloj"|"cronometro"|"temporizador")`
- `set_duration(segundos)`

### 3.4 Señales

- `alarmTriggered(str)`
  - Emite el **mensaje** configurado cuando la alarma dispara.

- `timerFinished()`
  - Emite cuando el temporizador termina.

Compatibilidad:
- `finished()` se mantiene (si existía integración previa). En implementaciones nuevas se recomienda `timerFinished()`.

## 4) Requisitos funcionales (cómo se cumplen)

### 4.1 Actualización del tiempo

- El componente usa un `QTimer` interno con tick de 1 segundo.
- En modo reloj actualiza el display con la hora actual.
- En modo timer actualiza el display con el tiempo restante o transcurrido.

### 4.2 Formato 12/24h

- Controlado por la propiedad `use24HourFormat`.

### 4.3 Alarma

- Activable con `alarmEnabled`.
- Configurable con `alarmHour`, `alarmMinute`, `alarmMessage`.
- Cuando coincide la hora/minuto (y segundo 0) se emite `alarmTriggered(mensaje)`.

### 4.4 Temporizador/Cronómetro

- En TIMER, el comportamiento depende de `timerDirection`:
  - `COUNT_DOWN`: empieza en `durationSeconds` y baja hasta 0.
  - `COUNT_UP`: sube desde 0.
- Al finalizar (en regresivo cuando llega a 0), emite `timerFinished()`.

## 5) Cómo probar el componente

### 5.1 Ejecutar demo (modo desarrollo)

Desde la raíz del proyecto:

- `python demo_reloj.py`

Si tu demo acepta parámetros, por ejemplo:
- `python demo_reloj.py --modo temporizador --minutos 1 --autostart`

### 5.2 Ejecutable standalone del componente (requisito “2 EXE”)

Generar:
- Ejecuta `build_reloj_onefile.bat`

Resultado:
- `dist/RelojDigital.exe`

## 6) Traducciones (ES/EN)

Este apartado existe para que el evaluador pueda comprobar que el componente (y/o su demo/integración) funciona con un sistema de traducciones estándar de Qt.

- Fuente de traducciones (Qt Linguist): `resources/i18n/torneo_en.ts`
- Binario de traducciones: `resources/i18n/torneo_en.qm`

Compilar traducciones:
- `pyside6-lrelease resources\i18n\torneo_en.ts -qm resources\i18n\torneo_en.qm`

Nota importante:
- El archivo `.ts` de Qt es XML, pero usa la extensión `.ts` (“translation source”).

## 7) Regenerar la UI compilada (si se modifica el .ui)

Si editas `widgets/ui/reloj_digital.ui` en Qt Designer:

- `pyside6-uic widgets\ui\reloj_digital.ui -o widgets\ui_compiled\reloj_digital_ui.py`

## 8) Mapeo a criterios de evaluación (resumen rápido)

- **Componente visual reutilizable (Qt Designer + QWidget)**
  - `widgets/ui/reloj_digital.ui` + `widgets/reloj_digital.py`

- **Propiedades públicas**
  - `mode`, `timerDirection`, `use24HourFormat`, `alarmEnabled`, `alarmHour`, `alarmMinute`, `alarmMessage`, `durationSeconds`

- **Señales**
  - `alarmTriggered(str)` y `timerFinished()`

- **Alarma + temporizador**
  - Lógica en `widgets/reloj_digital.py` con `QTimer` interno

- **Demo autónoma**
  - `demo_reloj.py`

- **EXE separado del componente**
  - `build_reloj_onefile.bat` → `dist/RelojDigital.exe`
