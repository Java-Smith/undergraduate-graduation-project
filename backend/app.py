from flask import Flask
from flask_cors import CORS

from utils.response import success_response


app = Flask(__name__)
CORS(app)


@app.get("/api/health")
def health_check():
    return success_response({"status": "ok"}, msg="health check passed")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
