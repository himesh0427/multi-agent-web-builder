from shell_utils import run_command
import os
import requests
import json
from dotenv import load_dotenv
load_dotenv()

GITHUB_API_URL = "https://api.github.com"
HEADERS = {
    "Authorization": f"Bearer {os.environ['TOKEN']}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

def add_homepage_to_package_json(file_path="package.json", homepage_url="https://yourusername.github.io/your-repo"):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            package_data = json.load(file)

        package_data["homepage"] = homepage_url

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(package_data, file, indent=2)

        print(f"'homepage' added to {file_path}: {homepage_url}")

    except FileNotFoundError:
        print(f"Error: {file_path} not found.")
    except json.JSONDecodeError:
        print(f"Error: {file_path} is not a valid JSON file.")



def enable_workflow_permissions(username, repo_name):
    # First enable Actions
    actions_url = f"{GITHUB_API_URL}/repos/{username}/{repo_name}/actions/permissions"
    actions_data = {
        "enabled": True,
        "allowed_actions": "all"
    }
    response = requests.put(actions_url, headers=HEADERS, json=actions_data)
    if response.status_code not in [200, 204]:
        print(f"Failed to enable Actions: {response.text}")
        return

    # Then set workflow permissions
    workflow_url = f"{GITHUB_API_URL}/repos/{username}/{repo_name}/actions/permissions/workflow"
    workflow_data = {
        "default_workflow_permissions": "write",
        "can_approve_pull_request_reviews": True
    }
    
    response = requests.put(workflow_url, headers=HEADERS, json=workflow_data)
    if response.status_code in [200, 204]:
        print("GitHub Actions workflows have read & write permissions!")
    else:
        print(f"Failed to enable workflow permissions: {response.text}")



def setup_repo(username, repo_name, path):
    # Check if the repository already exists
    repo_url = f"{GITHUB_API_URL}/repos/{username}/{repo_name}"
    response = requests.get(repo_url, headers=HEADERS)

    if response.status_code == 200:
        print(f"Repository '{repo_name}' already exists. Skipping creation.")
    else:
        print(f"Creating repository '{repo_name}' on GitHub...")
        run_command(f"gh repo create {repo_name} --public", cwd=path)

    url = f"https://api.github.com/repos/{username}/{repo_name}"
    data = {"private": False}

    response = requests.patch(url, headers=HEADERS, json=data)

    if response.status_code == 200:
        print("Repository is now public!")
    else:
        print("Error:", response.json())



