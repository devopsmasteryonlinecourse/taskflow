"""WSGI entry point.

Production:   gunicorn --bind 0.0.0.0:8000 wsgi:app
Development:  flask --app wsgi run --host 0.0.0.0 --port 8000
"""

from app import create_app

app = create_app()
