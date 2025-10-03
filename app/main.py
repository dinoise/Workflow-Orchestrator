from os import environ, getenv
import sys

from flask import Flask

from __init__ import create_app

app: Flask = create_app()

env: str = getenv("ENV", "dev")
debug = True
if env == "prod":
    debug = False

if __name__ == '__main__':
    # Para SSE necesitamos usar gevent workers, no el servidor de desarrollo de Flask
    # El servidor de desarrollo NO soporta SSE correctamente
    from gevent import pywsgi
    from gevent import monkey

    # Patch stdlib para hacer todo async
    monkey.patch_all()

    port = int(environ.get('PORT', 8080))

    print(f"Starting server with gevent on http://0.0.0.0:{port}")
    print("SSE streaming is enabled")

    server = pywsgi.WSGIServer(('0.0.0.0', port), app)
    server.serve_forever()
