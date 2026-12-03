# StockPilot – Inventory Management & QA Automation

Proyecto académico individual – **Instituto Tecnológico de las Américas (ITLA)**

| | |
|---|---|
| **Estudiante** | Daury Gabriel Robles Mejía |
| **Matrícula** | 2025-2023 |
| **Repositorio** | https://github.com/Sir-Gabriel90xp/QA-Selenium-ITLA |
| **Tablero Jira** | https://gabriel90xp.atlassian.net/jira/software/projects/QA/boards/34 |

StockPilot es una aplicación web de gestión de inventario construida con **Python, Flask, SQLite, HTML, CSS y JavaScript**, acompañada de una suite de **15 pruebas automatizadas end-to-end** con **Selenium WebDriver + Pytest + pytest-html**, trazadas a las historias de usuario QA-1 a QA-5 de Jira.

---

## Contenido

1. [Funcionalidades](#1-funcionalidades)
2. [Tecnologías](#2-tecnologías)
3. [Estructura del proyecto](#3-estructura-del-proyecto)
4. [Instalación](#4-instalación)
5. [Ejecutar la aplicación](#5-ejecutar-la-aplicación)
6. [Credenciales de demostración](#6-credenciales-de-demostración)
7. [Ejecutar las pruebas](#7-ejecutar-las-pruebas)
8. [Evidencias](#8-evidencias)
9. [Matriz de trazabilidad Jira](#9-matriz-de-trazabilidad-jira)
10. [Diseño de la suite de pruebas](#10-diseño-de-la-suite-de-pruebas)
11. [Reglas de validación](#11-reglas-de-validación)
12. [Solución de problemas](#12-solución-de-problemas)

---

## 1. Funcionalidades

- **Inicio de sesión** con credenciales de demostración, contraseñas con hash (Werkzeug) y protección CSRF.
- **Dashboard de inventario** con indicadores: total de productos, unidades, valor del inventario y productos con stock bajo (≤ 5 unidades).
- **Crear productos**: nombre, SKU, categoría, cantidad, precio (RD$) y descripción.
- **Consultar y buscar** por nombre, SKU o categoría (sin distinción de mayúsculas). Una búsqueda vacía lista todo el inventario.
- **Actualizar productos** con el formulario precargado.
- **Eliminar con confirmación** mediante un modal (Cancelar / Sí, eliminar).
- **Validaciones del lado servidor** con mensajes por campo, y mensajes globales de éxito y error.
- **Nombre obligatorio, máximo 100 caracteres** (validado en servidor, en el formulario y en la restricción `CHECK` de SQLite).
- **Persistencia real en SQLite** (`instance/stockpilot.db`, se crea automáticamente).
- Interfaz moderna, minimalista y responsive, sin dependencias de CDN.

## 2. Tecnologías

| Capa | Herramienta |
|---|---|
| Backend | Python 3.10+, Flask 3.1 |
| Base de datos | SQLite 3 (módulo `sqlite3` de Python) |
| Frontend | HTML5 (Jinja2), CSS3, JavaScript (vanilla) |
| Automatización | Selenium WebDriver 4.54 (Python) |
| Framework de pruebas | Pytest 9.1 |
| Reportes | pytest-html 4.2 (+ JUnit XML) |
| Navegador | Google Chrome (ChromeDriver gestionado por Selenium Manager) |

## 3. Estructura del proyecto

```
QA-Selenium-ITLA/
├── app/                              # Aplicación Flask
│   ├── __init__.py                   # Fábrica create_app(), manejo de errores, filtros
│   ├── auth.py                       # Rutas de login / logout
│   ├── db.py                         # Conexión SQLite, esquema, usuarios demo, datos de ejemplo
│   ├── products.py                   # Dashboard, búsqueda y CRUD de productos
│   ├── security.py                   # login_required, CSRF, carga del usuario en sesión
│   ├── validators.py                 # Reglas de validación de productos
│   ├── static/
│   │   ├── css/styles.css            # Estilos de la interfaz
│   │   ├── js/app.js                 # Modal de eliminación, contadores, alertas
│   │   └── img/logo.svg
│   └── templates/                    # Vistas Jinja2
│       ├── base.html  _flashes.html  login.html
│       ├── dashboard.html  product_form.html  error.html
├── tests/                            # Suite Selenium + Pytest
│   ├── conftest.py                   # Servidor real, driver Chrome, capturas, columnas Jira del reporte
│   ├── pages/                        # Page Object Model
│   │   ├── base_page.py              # Esperas explícitas y utilidades comunes
│   │   ├── login_page.py
│   │   ├── dashboard_page.py         # Dashboard + modal de eliminación
│   │   └── product_form_page.py
│   ├── utils/
│   │   ├── data_factory.py           # Datos únicos por prueba (UUID)
│   │   ├── db_helper.py              # Preparación y verificación directa en SQLite
│   │   └── settings.py               # Credenciales demo y URLs de Jira
│   ├── test_qa1_login.py             # QA-1 (TC-01 a TC-03)
│   ├── test_qa2_create_product.py    # QA-2 (TC-04 a TC-06)
│   ├── test_qa3_search_product.py    # QA-3 (TC-07 a TC-09)
│   ├── test_qa4_update_product.py    # QA-4 (TC-10 a TC-12)
│   └── test_qa5_delete_product.py    # QA-5 (TC-13 a TC-15)
├── reports/                          # Evidencias generadas (report.html, junit.xml, screenshots/)
├── scripts/                          # Scripts para Windows
│   ├── setup.bat                     # Crea .venv e instala dependencias
│   ├── start_app.bat                 # Inicia la aplicación y abre el navegador
│   ├── run_tests.bat                 # Pruebas con Chrome visible
│   └── run_tests_headless.bat        # Pruebas en modo headless
├── run.py                            # Punto de entrada de la aplicación
├── pytest.ini                        # Configuración de Pytest y del reporte
├── requirements.txt
├── .gitignore
└── README.md
```

## 4. Instalación

**Requisitos:** Python 3.10 o superior (marcar *Add python.exe to PATH* al instalar) y Google Chrome actualizado.

### Windows (recomendado)

```bat
git clone https://github.com/Sir-Gabriel90xp/QA-Selenium-ITLA.git
cd QA-Selenium-ITLA
scripts\setup.bat
```

`setup.bat` crea el entorno virtual `.venv` e instala `requirements.txt`. Los demás scripts lo ejecutan automáticamente si el entorno no existe.

### Manual (Windows, Linux o macOS)

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
```

## 5. Ejecutar la aplicación

```bat
scripts\start_app.bat
```

o manualmente:

```bash
python run.py                # http://127.0.0.1:5000
python run.py --open         # abre el navegador automáticamente
python run.py --port 8080    # otro puerto
python run.py --reset-db     # recrea la base de datos con 8 productos de ejemplo
```

La base de datos se crea en `instance/stockpilot.db` en el primer inicio, con los usuarios demo y productos de ejemplo.

## 6. Credenciales de demostración

| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `Admin123!` | Administrador Demo (usado por las pruebas) |
| `qa.tester` | `Tester123!` | QA Tester Demo |

## 7. Ejecutar las pruebas

Las pruebas **levantan la aplicación automáticamente** en un puerto libre con una base SQLite temporal y aislada. No es necesario iniciar `run.py` antes, y tu base `instance/stockpilot.db` nunca se modifica.

### Con Chrome visible

```bat
scripts\run_tests.bat
```
```bash
pytest
```

### En modo headless (sin ventana)

```bat
scripts\run_tests_headless.bat
```
```bash
pytest --headless
# alternativa con variable de entorno (PowerShell):  $env:HEADLESS="1"; pytest
```

### Ejecuciones parciales

```bash
pytest -m login                     # solo QA-1 (también: create, search, update, delete)
pytest tests/test_qa4_update_product.py
pytest -k "qa5_cancelar"            # una prueba específica
pytest --window-size 1366,768       # otro tamaño de ventana
```

Los scripts `.bat` aceptan los mismos argumentos, por ejemplo `scripts\run_tests.bat -m delete`.

## 8. Evidencias

Cada ejecución genera, dentro de `reports/`:

| Archivo | Contenido |
|---|---|
| `reports/report.html` | Reporte pytest-html autocontenido, con columnas **Caso**, **Jira** (enlace a la historia), **Escenario** y **Descripción**, metadatos del proyecto y la captura incrustada de cada prueba. |
| `reports/screenshots/` | Una imagen PNG por escenario, tomada por Selenium al finalizar la prueba, tanto si pasa como si falla. |
| `reports/junit.xml` | Resultados en formato JUnit (útil para CI o para importar en herramientas de gestión de pruebas). |

Nombre de cada captura: `<Caso>_<Jira>_<prueba>_<RESULTADO>.png`, por ejemplo:

```
TC-02_QA-1_test_qa1_login_contrasena_incorrecta_PASSED.png
TC-11_QA-4_test_qa4_actualizar_producto_nombre_vacio_FAILED.png
```

> Al iniciar cada ejecución se vacía `reports/screenshots/`, para que el reporte y las imágenes correspondan exactamente a la misma corrida. Si deseas conservar una ejecución anterior, copia la carpeta `reports/` antes de volver a ejecutar.
>
> Las evidencias se generan en cada máquina y están excluidas de Git (`.gitignore`); ejecuta la suite para producir las tuyas.

## 9. Matriz de trazabilidad Jira

| Caso | Historia Jira | Escenario | Prueba automatizada | Verificación principal |
|---|---|---|---|---|
| TC-01 | QA-1: Login | Camino feliz | `test_qa1_login_credenciales_validas` | Redirige a /dashboard, mensaje de bienvenida, usuario visible, sesión activa |
| TC-02 | QA-1: Login | Negativo | `test_qa1_login_contrasena_incorrecta` | Mensaje "Usuario o contraseña incorrectos.", permanece en /login, sin sesión |
| TC-03 | QA-1: Login | Límites | `test_qa1_login_campos_vacios` | Mensaje "El usuario y la contraseña son obligatorios.", sin sesión |
| TC-04 | QA-2: Crear | Camino feliz | `test_qa2_crear_producto_valido` | Mensaje de éxito, fila en la tabla y registro en SQLite con los valores exactos |
| TC-05 | QA-2: Crear | Negativo | `test_qa2_crear_producto_nombre_vacio` | Error en el campo nombre, datos conservados, nada se guarda en SQLite |
| TC-06 | QA-2: Crear | Límites | `test_qa2_crear_producto_nombre_100_caracteres` | Contador 100/100, nombre de 100 caracteres guardado íntegro |
| TC-07 | QA-3: Consultar | Camino feliz | `test_qa3_buscar_producto_existente` | 1 resultado exacto con nombre, SKU, cantidad y precio correctos |
| TC-08 | QA-3: Consultar | Negativo | `test_qa3_buscar_producto_inexistente` | Estado "Sin resultados", 0 filas |
| TC-09 | QA-3: Consultar | Límites | `test_qa3_busqueda_vacia` | Búsqueda vacía/espacios lista todo: filas = total en SQLite |
| TC-10 | QA-4: Actualizar | Camino feliz | `test_qa4_actualizar_producto_valido` | Formulario precargado, cambios visibles y persistidos |
| TC-11 | QA-4: Actualizar | Negativo | `test_qa4_actualizar_producto_nombre_vacio` | Error en nombre, registro en SQLite sin cambios |
| TC-12 | QA-4: Actualizar | Límites | `test_qa4_actualizar_producto_nombre_100_caracteres` | Nombre de 100 caracteres actualizado y persistido |
| TC-13 | QA-5: Eliminar | Camino feliz | `test_qa5_confirmar_eliminacion` | Modal con el nombre correcto, producto eliminado de la UI y de SQLite, otros intactos |
| TC-14 | QA-5: Eliminar | Negativo | `test_qa5_cancelar_eliminacion` | Modal se cierra, producto sigue en la UI y en SQLite (también tras recargar) |
| TC-15 | QA-5: Eliminar | Límites | `test_qa5_eliminar_ultimo_registro` | Al eliminar el único producto: estado "inventario vacío", indicador en 0, tabla vacía en SQLite |

Cada prueba se marca con `@pytest.mark.jira("QA-n", tc="TC-nn", scenario="...")`; el reporte HTML muestra esos datos y enlaza a `https://gabriel90xp.atlassian.net/browse/QA-n`.

## 10. Diseño de la suite de pruebas

- **Solo Selenium WebDriver + Pytest + pytest-html.** No se usa Selenium IDE ni Playwright.
- **Page Object Model** (`tests/pages/`): las pruebas no contienen localizadores; cada pantalla expone acciones (`login()`, `search()`, `click_delete()`) y lecturas (`row_data()`, `field_error()`).
- **Identificadores estables:** todos los elementos que usan las pruebas tienen el atributo `data-testid`, independiente de estilos y textos.
- **Esperas explícitas:** `WebDriverWait` + `expected_conditions` (visibilidad, clicable, invisibilidad, `staleness_of` tras cada envío de formulario y `document.readyState`). El *implicit wait* está en 0 y no se usa `time.sleep`.
- **Fixtures** (`tests/conftest.py`):
  - `live_server` (sesión): ejecuta la app Flask real en un hilo con una base SQLite temporal.
  - `driver` (función): un Chrome nuevo por prueba, visible o headless.
  - `dashboard`: inicia sesión por la interfaz con las credenciales demo.
  - `product_factory`: crea productos con datos únicos directamente en SQLite y los elimina al terminar.
  - `empty_inventory`: deja la tabla vacía para el escenario del último registro.
- **Datos independientes:** cada prueba genera nombres y SKU únicos (UUID), por lo que las pruebas pueden ejecutarse en cualquier orden o de forma individual.
- **Assertions reales:** cada escenario verifica la interfaz (mensajes, filas, contadores, URL) **y** la persistencia consultando SQLite directamente.
- **Captura automática:** el hook `pytest_runtest_makereport` toma la captura de cada prueba (exitosa o fallida), la guarda en `reports/screenshots/` y la incrusta en el reporte.

## 11. Reglas de validación

| Campo | Regla | Mensaje |
|---|---|---|
| Nombre | Obligatorio | El nombre del producto es obligatorio. |
| Nombre | Máximo 100 caracteres | El nombre no puede exceder 100 caracteres. |
| SKU | Obligatorio, único, 3–20 caracteres (A-Z, 0-9, guion) | El SKU es obligatorio. / Ya existe un producto con este SKU. |
| Categoría | Valor de la lista | Selecciona una categoría válida. |
| Cantidad | Entero entre 0 y 1,000,000 | La cantidad es obligatoria. / La cantidad debe ser un número entero… |
| Precio | Número entre 0 y 10,000,000, máximo 2 decimales | El precio es obligatorio. / El precio debe ser un número… |
| Descripción | Opcional, máximo 500 caracteres | La descripción no puede exceder 500 caracteres. |
| Login | Usuario y contraseña obligatorios | El usuario y la contraseña son obligatorios. |
| Login | Credenciales válidas | Usuario o contraseña incorrectos. |

## 12. Solución de problemas

| Problema | Solución |
|---|---|
| `'python' no se reconoce como un comando` | Reinstala Python marcando *Add python.exe to PATH*, o usa `py -3` en lugar de `python`. |
| `SessionNotCreatedException` / versión de ChromeDriver | Actualiza Google Chrome. Selenium Manager descarga el ChromeDriver correcto automáticamente (requiere internet la primera vez). |
| Sin internet / red restringida | Descarga el ChromeDriver de tu versión de Chrome y define la variable `CHROMEDRIVER_PATH` con su ruta, p. ej. `set CHROMEDRIVER_PATH=C:\tools\chromedriver.exe`. |
| Chrome instalado en una ruta no estándar | Define `CHROME_BINARY` con la ruta de `chrome.exe`. |
| El puerto 5000 está ocupado | `python run.py --port 8080`. Las pruebas no se ven afectadas: usan un puerto libre aleatorio. |
| Quiero reiniciar los datos de la app | `python run.py --reset-db` |

---

Proyecto académico – ITLA · Daury Gabriel Robles Mejía · Matrícula 2025-2023
