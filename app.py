from flask import Flask, render_template, request, Response
import threading
import time
import os
import json
from agent_client import callAgentAPI
from task_runner import run_developer, run_designer, get_App_js
from shell_utils import run_command, safe_name
from debugger import debug_build_error
from build_logger import run_command_with_logging
from deployer import deploy_project

app = Flask(__name__)

# Global variables to store updates
STATUS_UPDATES = []
MAX_ATTEMPTS = 10
USERNAME = os.environ["GITHUB_USERNAME"]

def update_build_script(PACKAGE_JSON_PATH):
    try:
        # Read package.json
        with open(PACKAGE_JSON_PATH, "r", encoding="utf-8") as file:
            package_data = json.load(file)

        # Ensure "scripts" exists
        if "scripts" not in package_data:
            package_data["scripts"] = {}

        # Update or add the build script
        package_data["scripts"]["build"] = "ESLINT_NO_DEV_ERRORS=true CI=false react-scripts build"

        # Write the updated package.json back
        with open(PACKAGE_JSON_PATH, "w", encoding="utf-8") as file:
            json.dump(package_data, file, indent=2)

        print("✅ Successfully updated package.json with the modified build script.")

    except (json.JSONDecodeError, FileNotFoundError) as e:
        print(f"❌ Error: {e}")

def send_update(message):
    """ Append new update message to STATUS_UPDATES. """
    STATUS_UPDATES.append(f"data: {message}\n\n")

def build_project(prompt, project_name):
    """ Runs the long process and updates status dynamically. """
    try:
        send_update(f"Starting project: {project_name}")

        # Setup project path
        PATH = os.path.join(os.getcwd(), "user_generated", project_name)
        os.makedirs(PATH, exist_ok=True)


        # Create React app
        send_update("Initializing React project...")
        run_command(f"npx create-react-app {project_name} --template typescript", cwd=os.path.join(os.getcwd(), "user_generated"))
        
        # Update build script
        update_build_script(PATH + "/package.json")

        # Start orchestration agent
        send_update("Calling Orchestrate Agent...")
        project_manager_agent = "orchestrate-tech"
        agent1_op = callAgentAPI(project_manager_agent, prompt)['response']
        json.dump(agent1_op, open(f'{PATH}/agent_output.json', 'w'))

        # Call design and development agents
        send_update("Running Design Agent...")
        des_files = run_designer(agent1_op, PATH)


        send_update("Running Developer Agent...")
        dev_files = run_developer(agent1_op, PATH)

        send_update("Getting App.tsx...")
        app_file = get_App_js(agent1_op, PATH)

        # Build loop with retries
        for attempt in range(1, MAX_ATTEMPTS + 1):
            send_update(f"Build Attempt {attempt}...")
            try:
                run_command_with_logging("npm run build", cwd=PATH)
                break
            except Exception:
                if attempt == MAX_ATTEMPTS:
                    send_update(f"Build failed after {MAX_ATTEMPTS} attempts. Check logs.")
                    return

                send_update("Build Failed. Analyzing the error...")
                with open(f"{PATH}/error_log.txt", "r") as f:
                    error_log = f.read()

                file_contents = {}
                for file in set(des_files + dev_files + app_file):
                    with open(PATH + file, "r") as f:
                        file_contents[file] = f.read()

                updated_files = debug_build_error(error_log, file_contents, PATH)

                for file_path, content in updated_files.items():
                    send_update(f"Updating: {file_path}")
                    with open(PATH + file_path, "w") as f:
                        f.write(content)

        send_update("Build Successful!")

        # Deploy the project
        send_update("Deploying the app...")
        deploy_project(PATH, USERNAME, project_name)
        send_update(f"Github repo link: https://github.com/{USERNAME}/{project_name}.git")
        send_update(f"Site will be live shortly at: https://{USERNAME}.github.io/{project_name}")

    except Exception as e:
        send_update(f"Error: {str(e)}")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start_process():
    """ Start the project building process asynchronously. """
    global STATUS_UPDATES
    STATUS_UPDATES = []  # Reset updates

    import hashlib
    import time

    timestamp = str(int(time.time()))  # Get current timestamp
    hash_suffix = hashlib.sha1(timestamp.encode()).hexdigest()[:6]  # Generate a short hash

    name = safe_name(request.form.get("project_name", ""))
    prompt = request.form.get("project_prompt", "").strip().lower()

    if not name or not prompt:
        return "Missing project name or prompt", 400

    project_name = f"{name}_{hash_suffix}"

    # Run process in a new thread
    threading.Thread(target=build_project, args=(prompt, project_name), daemon=True).start()

    return "Process started", 202

@app.route("/stream")
def stream():
    """ SSE endpoint to stream status updates. """
    def event_stream():
        last_update = 0
        while True:
            if len(STATUS_UPDATES) > last_update:
                yield STATUS_UPDATES[last_update]
                last_update += 1
            time.sleep(1)

    return Response(event_stream(), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(debug=False, threaded=True)
