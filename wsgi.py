"""WSGI entry point for hosting (PythonAnywhere, Render, any WSGI server).

PythonAnywhere: in the Web tab, open the WSGI configuration file and replace
its contents with the lines from DEPLOY.md (they import `application` below).
Render / gunicorn:  gunicorn wsgi:application
"""
from app import create_app

application = create_app()
app = application
