import os
import yaml
import subprocess
import re
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory

app = Flask(__name__)

# Security configuration
# Use environment variable for secret key, fallback to random dev key
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-key-" + os.urandom(24).hex()
)

# Paths
BASE_DIR = Path(__file__).parent
SOURCES_DIR = BASE_DIR / "sources"
OUTPUT_DIR = BASE_DIR / "output"

# Ensure directories exist
SOURCES_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


@app.route("/")
def index():
    """Main dashboard"""
    return render_template("index.html")


@app.route("/api/configs")
def list_configs():
    """List all YAML configuration files"""
    configs = []
    for yaml_file in SOURCES_DIR.glob("*.yaml"):
        configs.append(
            {
                "name": yaml_file.stem,
                "path": str(yaml_file.relative_to(BASE_DIR)),
                "modified": yaml_file.stat().st_mtime,
            }
        )
    return jsonify(configs)


@app.route("/api/config/<filename>", methods=["GET", "POST"])
def handle_config(filename):
    """Get or update a configuration file"""

    # Validate filename to prevent path traversal attacks
    # Allow alphanumeric, underscore, hyphen only
    if not re.match(r"^[a-zA-Z0-9_-]+$", filename):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid configuration name. Use only letters, numbers, hyphens, and underscores.",
                }
            ),
            400,
        )

    config_path = SOURCES_DIR / f"{filename}.yaml"

    if request.method == "GET":
        if config_path.exists():
            with open(config_path, "r") as f:
                return jsonify({"content": f.read(), "exists": True})
        else:
            # Return template for new config
            template = """data_sources:
  example_photos:
    type: photos
    path: ~/Pictures
    description: My photo library
    enabled: true

  example_notes:
    type: notes
    path: ~/Documents/Notes
    description: My notes
    file_extensions: [".md", ".txt"]
    enabled: false
"""
            return jsonify({"content": template, "exists": False})

    elif request.method == "POST":
        content = request.json.get("content", "")
        try:
            # Validate YAML
            yaml.safe_load(content)
            # Save file
            with open(config_path, "w") as f:
                f.write(content)
            return jsonify({"success": True, "message": "Configuration saved"})
        except yaml.YAMLError as e:
            return jsonify({"success": False, "error": str(e)}), 400


@app.route("/api/run", methods=["POST"])
def run_analysis():
    """Run the analysis with specified configuration"""
    config_file = request.json.get("config")
    if not config_file:
        return jsonify({"success": False, "error": "No configuration specified"}), 400

    config_path = SOURCES_DIR / f"{config_file}.yaml"
    if not config_path.exists():
        return jsonify({"success": False, "error": "Configuration file not found"}), 404

    # Create timestamped output directory with config name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = OUTPUT_DIR / f"{config_file}_{timestamp}"

    try:
        # Run the main.py script
        cmd = [
            "pipenv",
            "run",
            "python",
            "main.py",
            "--config",
            str(config_path),
            "--output",
            str(output_path),
        ]

        # Run with timeout (5 minutes default, configurable via env)
        timeout_seconds = int(os.environ.get("ANALYSIS_TIMEOUT", "300"))
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout_seconds
        )

        # Save logs to file
        log_file = output_path / "analysis.log"
        with open(log_file, "w") as f:
            f.write(f"=== Analysis Run: {config_file} ===\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Command: {' '.join(cmd)}\n")
            f.write("\n=== STDOUT ===\n")
            f.write(result.stdout)
            f.write("\n=== STDERR ===\n")
            f.write(result.stderr)
            f.write(f"\n=== Exit Code: {result.returncode} ===\n")

        if result.returncode == 0:
            return jsonify(
                {
                    "success": True,
                    "config_name": config_file,
                    "output_path": str(output_path.relative_to(BASE_DIR)),
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                }
            )
        else:
            return (
                jsonify({"success": False, "error": result.stderr or result.stdout}),
                500,
            )

    except subprocess.TimeoutExpired:
        # Analysis took too long
        error_msg = f"Analysis timed out after {timeout_seconds} seconds. The analysis may still be running in the background."
        # Try to save partial logs if available
        try:
            log_file = output_path / "analysis.log"
            with open(log_file, "w") as f:
                f.write(f"=== Analysis Run: {config_file} ===\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Status: TIMEOUT after {timeout_seconds} seconds\n")
                f.write(f"Command: {' '.join(cmd)}\n")
        except Exception as e:
            print(f"ERROR: {e}")
        return jsonify({"success": False, "error": error_msg, "timeout": True}), 504

    except Exception as e:
        return jsonify({"success": False, "error": f"Unexpected error: {str(e)}"}), 500


@app.route("/api/outputs")
def list_outputs():
    """List all generated outputs"""
    outputs = []
    for output_dir in OUTPUT_DIR.glob("*_*"):
        if not output_dir.is_dir():
            continue

        # Check for either wrapped_report.html or digital_life_wrapped_*.html
        report_path = output_dir / "wrapped_report.html"
        report_filename = "wrapped_report.html"

        if not report_path.exists():
            # Look for digital_life_wrapped_*.html files
            digital_life_reports = list(output_dir.glob("digital_life_wrapped_*.html"))
            if digital_life_reports:
                report_path = digital_life_reports[0]
                report_filename = report_path.name

        # Parse name to extract config and timestamp
        parts = output_dir.name.rsplit("_", 2)
        if len(parts) >= 3:
            config_name = "_".join(parts[:-2]) if len(parts) > 3 else parts[0]
            timestamp_str = f"{parts[-2]}_{parts[-1]}"
            try:
                timestamp_obj = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
                formatted_time = timestamp_obj.strftime("%b %d, %I:%M %p")
            except Exception:
                formatted_time = timestamp_str
        else:
            config_name = output_dir.name
            formatted_time = ""

        # Check for log file
        log_path = output_dir / "analysis.log"
        has_log = log_path.exists()

        outputs.append(
            {
                "name": output_dir.name,
                "config_name": config_name,
                "formatted_time": formatted_time,
                "path": str(output_dir.relative_to(BASE_DIR)),
                "report_filename": report_filename,
                "has_report": report_path.exists(),
                "has_log": has_log,
                "created": output_dir.stat().st_mtime,
            }
        )
    outputs.sort(key=lambda x: x["created"], reverse=True)
    return jsonify(outputs)


@app.route("/view/<path:filepath>")
def view_output(filepath):
    """Serve output files"""
    file_path = BASE_DIR / filepath
    if file_path.exists() and file_path.is_relative_to(OUTPUT_DIR):
        return send_from_directory(file_path.parent, file_path.name)
    return "File not found", 404


@app.route("/api/log/<path:output_path>")
def get_log(output_path):
    """Get log content for an output"""
    log_path = BASE_DIR / output_path / "analysis.log"
    if log_path.exists() and log_path.is_relative_to(OUTPUT_DIR):
        with open(log_path, "r") as f:
            content = f.read()
        return jsonify({"content": content, "exists": True})
    return jsonify({"content": "No log file found", "exists": False})


if __name__ == "__main__":
    # Make debug mode configurable via environment variable
    debug_mode = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")
    port = int(os.environ.get("FLASK_PORT", "5555"))
    host = os.environ.get("FLASK_HOST", "127.0.0.1")

    app.run(host=host, debug=debug_mode, port=port)
