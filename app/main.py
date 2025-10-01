from os import environ

from flask import Flask

from __init__ import create_app

app: Flask = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(environ.get('PORT', 8080)))
