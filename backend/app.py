import os
import json
import PyPDF2
import docx
import traceback
from flask import Flask, request, jsonify, session
# from flask_cors import CORS
from db import SessionLocal, Base, engine
import models
from ai import analyze_resume

# Create DB tables if they don't exist
Base.metadata.create_all(bind=engine)

app = Flask(__name__)
app.secret_key = "cpanel_api_secret_key"
# Restore CORS with specific origins to prevent the 500 ValueError crash.
from flask_cors import CORS

CORS(app, supports_credentials=True, origins=["http://localhost:4200", "https://sidheshwarudgire.in"])

# pyrefly: ignore [missing-import]
from flasgger import Swagger
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,  # all in
            "model_filter": lambda tag: True,  # all in
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/"
}
swagger = Swagger(app, config=swagger_config)

from werkzeug.exceptions import HTTPException

# --- ERROR HANDLER (For cPanel debugging) ---
@app.errorhandler(Exception)
def handle_exception(e):
    error_details = traceback.format_exc()
    try:
        with open(os.path.join(os.path.dirname(__file__), "stderr.log"), "a") as f:
            f.write("\n--- API RUNTIME ERROR ---\n")
            f.write(f"URL: {request.url}\n")
            f.write(f"PATH: {request.path}\n")
            f.write(error_details + "\n")
    except:
        pass

    if isinstance(e, HTTPException):
        # Even for 404s, return 200 with error data for debugging so cPanel doesn't hide it
        return jsonify({"error": e.name, "description": e.description}), 200

    # CRITICAL: We return 200 OK here so that cPanel LiteSpeed does not intercept the 500 error page!
    return jsonify({"error": "Internal Server Error", "details": str(e), "traceback": error_details}), 200

@app.errorhandler(HTTPException)
def handle_http_exception(e):
    # Explicitly catch 404, 401, 405 etc. to prevent LiteSpeed from throwing 500 HTML pages
    return jsonify({"error": e.name, "description": e.description, "code": e.code}), 200

# --- API ROUTES ---

@app.before_request
def log_request_info():
    with open(os.path.join(os.path.dirname(__file__), "stderr.log"), "a") as f:
        f.write(f"\n[INCOMING REQUEST] {request.method} {request.url}\n")

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Welcome to the AI Career API! Access /docs/ for documentation."}), 200

@app.route("/api/signup", methods=["POST"])
def api_signup():
    """
    User Signup
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            email:
              type: string
            password:
              type: string
    responses:
      201:
        description: User created successfully
      400:
        description: Email and password are required
      409:
        description: User already exists!
    """
    db = SessionLocal()
    data = request.get_json(silent=True) or request.form

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    existing_user = db.query(models.User).filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "User already exists!"}), 409

    user = models.User(email=email, password=password)
    db.add(user)
    db.commit()

    return jsonify({"message": "User created successfully. You can now login."}), 201


@app.route("/api/login", methods=["POST"])
def api_login():
    """
    User Login
    ---
    tags:
      - Authentication
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            email:
              type: string
            password:
              type: string
    responses:
      200:
        description: Login successful
      401:
        description: Invalid Credentials
    """
    db = SessionLocal()
    data = request.get_json(silent=True) or request.form

    email = data.get("email")
    password = data.get("password")

    user = db.query(models.User).filter_by(email=email, password=password).first()
    if user:
        session["user"] = user.email
        return jsonify({"message": "Login successful", "email": user.email}), 200
    else:
        return jsonify({"error": "Invalid Credentials"}), 401


@app.route("/api/logout", methods=["POST"])
def api_logout():
    """
    User Logout
    ---
    tags:
      - Authentication
    responses:
      200:
        description: Logged out successfully
    """
    session.pop("user", None)
    return jsonify({"message": "Logged out successfully"}), 200


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """
    Analyze Resume
    ---
    tags:
      - Analysis
    consumes:
      - multipart/form-data
      - application/json
    parameters:
      - in: formData
        name: role
        type: string
        required: true
        description: The target job role
      - in: formData
        name: resume_text
        type: string
        required: false
        description: The text content of the resume (if not uploading a file)
      - in: formData
        name: resume
        type: file
        required: false
        description: The resume file (PDF or DOCX)
    responses:
      200:
        description: Analysis complete
      400:
        description: Missing input or error reading file
      401:
        description: Unauthorized
      500:
        description: Error analyzing resume
    """
    if "user" not in session:
        return jsonify({"error": "Unauthorized. Please login first."}), 401
        
    user_goal = request.form.get("role") or (request.get_json(silent=True) or {}).get("role")
    resume_text = request.form.get("resume_text") or (request.get_json(silent=True) or {}).get("resume_text")
    file = request.files.get("resume")

    if not user_goal:
        return jsonify({"error": "User role/goal is required"}), 400

    # File Handling
    if file and file.filename != "":
        if file.filename.endswith(".pdf"):
            try:
                reader = PyPDF2.PdfReader(file)
                text = ''
                for page in reader.pages:
                    text += page.extract_text() or ""
                resume_text = text
            except Exception as e:
                return jsonify({"error": "Error reading PDF", "details": str(e)}), 400
        elif file.filename.endswith(".docx"):
            try:
                doc = docx.Document(file)
                text = ''
                for para in doc.paragraphs:
                    text += para.text + "\n"
                resume_text = text
            except Exception as e:
                return jsonify({"error": "Error reading DOCX", "details": str(e)}), 400
        else:
            return jsonify({"error": "Please upload a PDF or DOCX file"}), 400

    if not resume_text:
        return jsonify({"error": "Resume text or file is required"}), 400

    try:
        # Call AI function
        result = analyze_resume(resume_text, user_goal)

        # Save to DB
        db = SessionLocal()
        user = db.query(models.User).filter_by(email=session["user"]).first()
        report = models.Report(
            user_id=user.id,
            resume_text=resume_text,
            result=json.dumps(result)
        )
        db.add(report)
        db.commit()

        # Include report ID in response
        return jsonify({
            "message": "Analysis complete",
            "report_id": report.id,
            "data": result
        }), 200

    except Exception as e:
        return jsonify({"error": "Error analyzing resume", "details": str(e)}), 500


@app.route("/api/history", methods=["GET"])
def api_history():
    """
    Get Analysis History
    ---
    tags:
      - Analysis
    responses:
      200:
        description: Successfully retrieved history
      401:
        description: Unauthorized
    """
    if "user" not in session:
        return jsonify({"error": "Unauthorized. Please login first."}), 401

    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()

    reports = db.query(models.Report).filter_by(user_id=user.id).all()

    history_data = []
    for r in reports:
        try:
            parsed_result = json.loads(r.result) if r.result else {}
        except:
            parsed_result = r.result

        history_data.append({
            "id": r.id,
            "result": parsed_result
        })

    return jsonify({"history": history_data}), 200

if __name__ == "__main__":
    app.run(debug=True)
