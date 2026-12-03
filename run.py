"""Punto de entrada para ejecutar StockPilot en local.

Uso:
    python run.py                 # http://127.0.0.1:5000
    python run.py --port 8080
    python run.py --reset-db      # recrea la base de datos con datos de ejemplo
"""
from __future__ import annotations

import argparse
import threading
import webbrowser

from app import create_app
from app.db import reset_db


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor de desarrollo de StockPilot")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--reset-db", action="store_true", help="Recrear la base de datos antes de iniciar")
    parser.add_argument("--open", action="store_true", help="Abrir el navegador al iniciar")
    args = parser.parse_args()

    app = create_app()
    if args.reset_db:
        with app.app_context():
            reset_db(seed_samples=True)
        print("Base de datos reiniciada con datos de ejemplo.")

    url = f"http://{args.host}:{args.port}"
    print(f"\n  StockPilot disponible en {url}")
    print("  Credenciales demo: admin / Admin123!\n")
    if args.open:
        threading.Timer(1.5, webbrowser.open, args=(url,)).start()
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
