"""WSGI entry point delegating to run.app."""
from run import app

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", True), port=5000)
