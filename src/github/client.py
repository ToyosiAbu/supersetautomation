import requests
from typing import List, Dict, Any, Optional
from datetime import datetime


class GitHubClient:
    """Client for interacting with GitHub API."""
    
    def __init__(self, token: str, repo_owner: str, repo_name: str):
        self.token = token
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def get_pull_requests(self, state: str = "open") -> List[Dict[str, Any]]:
        """Get all pull requests for the repository."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls"
        params = {"state": state}
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()
    
    def get_pull_request(self, pr_number: int) -> Dict[str, Any]:
        """Get a specific pull request."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_issues(self, state: str = "open", labels: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Get issues for the repository."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/issues"
        params = {"state": state}
        
        if labels:
            params["labels"] = ",".join(labels)
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()
    
    def create_issue_comment(self, issue_number: int, body: str) -> Dict[str, Any]:
        """Create a comment on an issue."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/issues/{issue_number}/comments"
        payload = {"body": body}
        
        response = requests.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    def add_label_to_issue(self, issue_number: int, label: str) -> Dict[str, Any]:
        """Add a label to an issue."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/issues/{issue_number}/labels"
        payload = [label]
        
        response = requests.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    def close_pull_request(self, pr_number: int, comment: Optional[str] = None) -> Dict[str, Any]:
        """Close a pull request."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
        payload = {"state": "closed"}
        
        if comment:
            self.create_issue_comment(pr_number, comment)
        
        response = requests.patch(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_pr_files(self, pr_number: int) -> List[Dict[str, Any]]:
        """Get files changed in a pull request."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}/files"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_pr_ci_status(self, pr_number: int) -> Dict[str, Any]:
        """Get the CI status of a pull request."""
        pr = self.get_pull_request(pr_number)
        head_sha = pr["head"]["sha"]
        
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/commits/{head_sha}/status"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def merge_pull_request(
        self, 
        pr_number: int, 
        commit_message: str,
        merge_method: str = "merge"
    ) -> Dict[str, Any]:
        """Merge a pull request."""
        url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}/merge"
        payload = {
            "commit_message": commit_message,
            "merge_method": merge_method
        }
        
        response = requests.put(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    def find_related_prs(self, search_terms: List[str]) -> List[Dict[str, Any]]:
        """Find PRs that might be related to security fixes based on search terms."""
        all_prs = self.get_pull_requests(state="open")
        related_prs = []
        
        for pr in all_prs:
            pr_text = f"{pr['title']} {pr['body']}".lower()
            if any(term.lower() in pr_text for term in search_terms):
                related_prs.append(pr)
        
        return related_prs
    
    def is_pr_ci_passing(self, pr_number: int) -> bool:
        """Check if a PR's CI is passing."""
        try:
            status = self.get_pr_ci_status(pr_number)
            return status.get("state") == "success"
        except Exception:
            return False