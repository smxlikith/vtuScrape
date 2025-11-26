import os
import logging
from flask import Flask
from flask_cors import CORS
from celery import Celery, Task

from app.extensions import db, migrate
from app.config import Config
from app.routes.auth import auth_bp
from app.routes.branch import branches_bp
from app.routes.batch import batch_bp
from app.routes.scrape import scrape_bp
from app.routes.students import students_bp
from app.routes.subjects import subjects_bp
from app.routes.gpa import gpa_bp
from app.errors import register_error_handler
from app.routes.results import results_bp


def celery_init_app(app: Flask) -> Celery:
	class FlaskTask(Task):
		def __call__(self, *args: object, **kwargs: object) -> object:
			with app.app_context():
				return self.run(*args, **kwargs)

	celery_app = Celery(app.name, task_cls=FlaskTask)
	celery_app.config_from_object(app.config["CELERY"])
	celery_app.set_default()
	app.extensions["celery"] = celery_app
	return celery_app


def create_app(config_override=None):
	app = Flask(__name__)
	app.config.from_object(Config)
	if config_override:
		app.config.update(config_override)

	CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

	db.init_app(app)
	migrate.init_app(app, db)
	celery_init_app(app)
	register_error_handler(app)

	app.register_blueprint(auth_bp)
	app.register_blueprint(batch_bp)
	app.register_blueprint(students_bp)
	app.register_blueprint(subjects_bp)
	app.register_blueprint(scrape_bp)
	app.register_blueprint(branches_bp)
	app.register_blueprint(results_bp)
	app.register_blueprint(gpa_bp)

	with app.app_context():
		if app.config.get("AUTO_CREATE_DB", True):
			db.create_all()

	os.makedirs(app.config['STORAGE_DIR'], exist_ok=True)
	logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')
	return app
