"""Flask extension objects.

They are created here (without an app) and attached to the app inside
create_app(). This "application factory" pattern avoids circular imports.
"""
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to open the admin panel."
login_manager.login_message_category = "warning"
login_manager.session_protection = "strong"
