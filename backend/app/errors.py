from flask import jsonify

def register_error_handler(app):
    @app.errorhandler(404)
    def route_not_found(e):
        return jsonify({"error": ["no such route"]}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": ["Method Not Allowed"]}), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": ["The server encountered an internal error"]}), 500
