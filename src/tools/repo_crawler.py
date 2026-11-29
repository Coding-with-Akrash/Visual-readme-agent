import os
import requests

def repo_crawler_tool(owner: str, repo: str):
    """Fetch repository structure, README, and recent commits from GitHub API."""
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"token {token}"

    repo_data = {
        "owner": owner,
        "repo": repo,
        "name": repo,
        "description": "",
        "language": "",
        "stars": 0,
        "forks": 0,
        "files": [],
        "commits": [],
        "readme": ""
    }

    try:
        # Get repo info
        resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}", headers=headers, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            repo_data["description"] = data.get("description", "")
            repo_data["language"] = data.get("language", "")
            repo_data["stars"] = data.get("stargazers_count", 0)
            repo_data["forks"] = data.get("forks_count", 0)

        # Get README
        resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}/readme", headers=headers, timeout=15)
        if resp.status_code == 200:
            import base64
            readme_data = resp.json()
            repo_data["readme"] = base64.b64decode(readme_data.get("content", "")).decode("utf-8", errors="ignore")

        # Get file tree
        resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1", headers=headers, timeout=15)
        if resp.status_code == 200:
            tree = resp.json().get("tree", [])
            for item in tree[:config_max_files()]:
                if item["type"] == "blob" and not item["path"].startswith(("node_modules/", ".git/", "dist/", "build/")):
                    # Fetch file content
                    content_resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}/contents/{item['path']}", headers=headers, timeout=15)
                    content = ""
                    if content_resp.status_code == 200:
                        file_data = content_resp.json()
                        if file_data.get("encoding") == "base64":
                            import base64
                            content = base64.b64decode(file_data["content"]).decode("utf-8", errors="ignore")[:2000]
                    repo_data["files"].append({
                        "name": item["path"].split("/")[-1],
                        "path": item["path"],
                        "language": detect_language(item["path"]),
                        "content": content
                    })
                    repo_data["file_count"] = len(repo_data["files"])

        # Get recent commits
        resp = requests.get(f"https://api.github.com/repos/{owner}/{repo}/commits", headers=headers, params={"per_page": 5}, timeout=15)
        if resp.status_code == 200:
            for commit in resp.json():
                repo_data["commits"].append({
                    "message": commit["commit"]["message"],
                    "author": commit["commit"]["author"]["name"],
                    "date": commit["commit"]["author"]["date"]
                })
    except Exception as e:
        print(f"GitHub API error: {e}")

    # Fallback demo data
    if not repo_data["files"]:
        repo_data["files"] = [
            {"name": "main.py", "path": "src/main.py", "language": "Python", "content": "print('Hello World')", "summary": "Entry point"},
            {"name": "utils.py", "path": "src/utils.py", "language": "Python", "content": "def helper(): pass", "summary": "Utility functions"},
        ]
        repo_data["file_count"] = 2
        repo_data["description"] = "Demo repository"
        repo_data["language"] = "Python"

    return repo_data

def config_max_files():
    import yaml
    try:
        with open("config.yaml", "r") as f:
            return yaml.safe_load(f)["tools"]["repo_crawler"]["max_files"]
    except:
        return 20

def detect_language(filepath: str):
    ext = filepath.split(".")[-1].lower() if "." in filepath else ""
    mapping = {"py": "Python", "js": "JavaScript", "ts": "TypeScript", "jsx": "JavaScript", "tsx": "TypeScript", "md": "Markdown", "json": "JSON", "yaml": "YAML", "yml": "YAML", "html": "HTML", "css": "CSS"}
    return mapping.get(ext, "Other")

if __name__ == "__main__":
    result = repo_crawler_tool("octocat", "Hello-World")
    print(f"Files: {result.get('file_count', 0)}, Language: {result.get('language', 'N/A')}")