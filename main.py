import os
from agent_client import callAgentAPI
from task_runner import run_developer, run_designer, get_App_js
from shell_utils import run_command, safe_name
from debugger import debug_build_error
from build_logger import run_command_with_logging
from deployer import deploy_project

MAX_ATTEMPTS = 10
USERNAME = os.environ["GITHUB_USERNAME"]


def main():
    name = safe_name(input("Enter the project name: "))
    if not name:
        print("Invalid project name.")
        return
    prompt = input("Enter the prompt: ")

    workspace = os.path.join(os.getcwd(), "user_generated")
    os.makedirs(workspace, exist_ok=True)
    path = os.path.join(workspace, name)
    run_command(f"npx create-react-app {name} --template typescript", cwd=workspace)

    plan = callAgentAPI("orchestrate-tech", prompt)["response"]
    des_files = run_designer(plan, path)
    dev_files = run_developer(plan, path)
    app_file = get_App_js(plan, path)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            run_command_with_logging("npm run build", cwd=path)
            break
        except Exception:
            if attempt == MAX_ATTEMPTS:
                print("Build Failed. Check error_log.txt")
                return

            print("Build Failed. Analyzing the error...")
            with open(f"{path}/error_log.txt", "r") as f:
                error_log = f.read()

            file_contents = {}
            for file in set(des_files + dev_files + app_file):
                with open(path + file, "r") as f:
                    file_contents[file] = f.read()

            for file_path, content in debug_build_error(error_log, file_contents, path).items():
                print(f"Updating: {file_path}")
                with open(path + file_path, "w") as f:
                    f.write(content)

    print("Build Successful. Deploying the app...")
    deploy_project(path, USERNAME, name)


if __name__ == "__main__":
    main()
