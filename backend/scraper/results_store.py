from flask import current_app
import os
import json


class Store:
	@staticmethod
	def _get_path(user_id, usn, semester, result_date, extension):
		filename = f"{usn}_{semester}_{result_date}.{extension}"
		user_dir = os.path.join(current_app.config['STORAGE_DIR'], str(user_id))
		os.makedirs(user_dir, exist_ok=True)
		return os.path.join(user_dir, filename)

	@staticmethod
	def as_html(user_id, usn, semester, result_date, content):
		path = Store._get_path(user_id, usn, semester, result_date.strftime("%Y-%m-%d"), "html")
		with open(path, "w") as f:
			f.write(content)
		return path

	@staticmethod
	def as_json(user_id, usn, semester, result_date, content):
		path = Store._get_path(user_id, usn, semester, result_date, "json")
		with open(path, "w") as f:
			json.dump(content, f)
		return path

	@staticmethod
	def as_pdf(user_id, usn, semester, result_date, content):
		# pdf conversion logic later
		pass
