from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from database import init_db, verify_user, register_user, save_excel_history, get_user_history  # Added get_user_history
from excel_service import process_excel_file
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

init_db()

@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", username=session["user"])

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json() if request.is_json else request.form
        username = data.get("username")
        password = data.get("password")
        
        if verify_user(username, password):
            session["user"] = username
            return jsonify({"status": "success", "message": "Login successful!"})
        return jsonify({"status": "error", "message": "Invalid credentials."}), 401
    return render_template("login.html")

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json() if request.is_json else request.form
    username = data.get("username")
    password = data.get("password")
    
    success, msg = register_user(username, password)
    if success:
        return jsonify({"status": "success", "message": msg})
    return jsonify({"status": "error", "message": msg}), 400

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/api/upload", methods=["POST"])
def upload():
    try:
        if "user" not in session:
            return jsonify({"status": "error", "message": "Session expired."}), 401

        if "file" not in request.files:
            return jsonify({"status": "error", "message": "No file received."}), 400
            
        file = request.files["file"]
        if not file or file.filename == "":
            return jsonify({"status": "error", "message": "No file selected."}), 400

        sort_by = request.form.get("sort_by", None)
        sort_order = request.form.get("sort_order", "desc")

        username = session["user"]
        filename = file.filename

        analysis, err = process_excel_file(file, sort_by=sort_by, sort_order=sort_order)
        if err:
            return jsonify({"status": "error", "message": err}), 400

        save_excel_history(
            username, 
            filename, 
            analysis["row_count"], 
            analysis["col_count"], 
            action_type="UPLOADED", 
            notes=f"Processed dataset ({analysis['row_count']} total rows)."
        )

        return jsonify({"status": "success", "analysis": analysis, "filename": filename})

    except Exception as e:
        print(f"Upload Error: {e}")
        return jsonify({"status": "error", "message": f"Server Error: {str(e)}"}), 500

# --- ADDED: API Endpoint to send history data to frontend ---
@app.route("/api/history", methods=["GET"])
def history():
    if "user" not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    
    username = session["user"]
    logs = get_user_history(username)
    return jsonify({"status": "success", "history": logs})

if __name__ == "__main__":
    app.run(debug=True, port=5000)