import requests
import json
import subprocess
import sys
import time

import getpass

# Try to get token from arguments or prompt
if len(sys.argv) > 1:
    TOKEN = sys.argv[1]
else:
    TOKEN = getpass.getpass("Please enter your GitHub Personal Access Token: ")

REPO_NAME = "tcml-vocabulary-analyzer"

headers = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}

def create_and_push():
    # 1. Create Repository
    print(f"Creating repository {REPO_NAME}...")
    data = {
        "name": REPO_NAME,
        "private": False,
        "auto_init": False,
        "description": "TCML Vocabulary Analyzer Tool"
    }
    
    response = requests.post("https://api.github.com/user/repos", headers=headers, json=data)
    
    repo_owner = ""
    
    if response.status_code == 201:
        print("Repository created successfully!")
        repo_info = response.json()
        repo_owner = repo_info['owner']['login']
        clone_url = repo_info['clone_url']
        auth_url = clone_url.replace("https://", f"https://{TOKEN}@")
        
        print(f"Pushing to {clone_url}...")
        
        # 2. Push Code
        subprocess.run(["git", "branch", "-M", "main"], check=True)
        subprocess.run(["git", "remote", "remove", "origin"], check=False)
        subprocess.run(["git", "remote", "add", "origin", auth_url], check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        
    elif response.status_code == 422:
        print("Repository already exists. Using existing...")
        user_resp = requests.get("https://api.github.com/user", headers=headers)
        if user_resp.status_code == 200:
            repo_owner = user_resp.json()['login']
            repo_url = f"https://{TOKEN}@github.com/{repo_owner}/{REPO_NAME}.git"
            
            subprocess.run(["git", "branch", "-M", "main"], check=True)
            subprocess.run(["git", "remote", "remove", "origin"], check=False)
            subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
            subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
        else:
            print("Failed to get user info.")
            return
            
    else:
        print(f"Failed to create repository. Status code: {response.status_code}")
        print(response.text)
        return

    # 3. Enable GitHub Pages
    print("Enabling GitHub Pages...")
    pages_url = f"https://api.github.com/repos/{repo_owner}/{REPO_NAME}/pages"
    pages_data = {
        "source": {
            "branch": "main",
            "path": "/"
        }
    }
    # Accept header specifically for Pages API might be needed or v3 is fine.
    # checking v3 docs, standard header is ok.
    
    p_response = requests.post(pages_url, headers=headers, json=pages_data)
    
    if p_response.status_code == 201 or p_response.status_code == 204:
        print("GitHub Pages enabled!")
    elif p_response.status_code == 409:
        print("GitHub Pages already enabled.")
    else:
        print(f"Note: Could not automatically enable Pages (Status {p_response.status_code}). You might need to turn it on in Settings > Pages.")
        print(p_response.text)

    print(f"\nSUCCESS! Your tool will be available at: https://{repo_owner}.github.io/{REPO_NAME}/")

if __name__ == "__main__":
    create_and_push()
