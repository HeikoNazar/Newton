import os

from flask import Flask, flash, redirect, url_for


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        MAX_CONTENT_LENGTH=1 * 1024 * 1024,  # 1 MB upload limit
        MOCK_MODE=True,  # shows the "demo data" notice in the footer
    )
    if test_config:
        app.config.update(test_config)

    from . import auth, submissions

    app.register_blueprint(auth.bp)
    app.register_blueprint(submissions.bp)

    @app.errorhandler(413)
    def file_too_large(_error):
        flash("That file is too large. The limit is 1 MB.", "error")
        return redirect(url_for("submissions.upload_page"))

    return app
