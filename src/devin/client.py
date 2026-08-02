import requests
import time
from typing import Dict, Any
from ..core.models import SecurityFix


class DevinClient:
    """Client for interacting with Devin API v3."""
    
    def __init__(self, api_key: str, org_id: str):
        self.api_key = api_key
        self.org_id = org_id
        self.base_url = f"https://api.devin.ai/v3/organizations/{org_id}"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def create_session(
        self, 
        prompt: str, 
        repo_url: str, 
        max_acu: int = 15
    ) -> Dict[str, Any]:
        """
        Create a Devin session with structured output.
        
        Returns: {session_id, url, status}
        """
        payload = {
            "prompt": prompt,
            "repos": [repo_url],
            "title": f"Security fix: {prompt[:50]}...",
            "max_acu_limit": max_acu,
            "devin_mode": "normal",
            "structured_output_required": True,
            "structured_output_schema": {
                "type": "object",
                "required": ["outcome", "summary"],
                "properties": {
                    "outcome": {
                        "enum": ["fixed", "partially_fixed", "blocked", "no_action_needed"]
                    },
                    "pr_url": {"type": "string"},
                    "summary": {"type": "string"},
                    "confidence": {
                        "enum": ["high", "medium", "low"]
                    }
                }
            }
        }
        
        print(f"Creating Devin session for: {repo_url}")
        response = requests.post(
            f"{self.base_url}/sessions",
            headers=self.headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        print(f"✓ Session created: {result.get('url')}")
        return result
    
    def poll_session(
        self, 
        session_id: str, 
        timeout: int = 3600,
        poll_interval: int = 10
    ) -> Dict[str, Any]:
        """
        Poll a Devin session until completion or timeout.
        
        Returns: The final session data with structured output
        """
        start_time = time.time()
        poll_count = 0
        
        print(f"Polling session {session_id} (timeout: {timeout}s)...")
        
        while time.time() - start_time < timeout:
            poll_count += 1
            try:
                response = requests.get(
                    f"{self.base_url}/sessions/{session_id}",
                    headers=self.headers,
                    timeout=30
                )
                response.raise_for_status()
                data = response.json()
                
                status = data.get("status")
                status_detail = data.get("status_detail")
                
                # Print progress every few polls
                if poll_count % 6 == 0:  # Every minute
                    print(f"  Status: {status} ({status_detail})")
                
                if status in ["exit", "finished", "error", "suspended"]:
                    print(f"✓ Session completed with status: {status}")
                    return data
                
            except requests.RequestException as e:
                print(f"  Poll error: {e}")
            
            time.sleep(poll_interval)
        
        raise TimeoutError(f"Session {session_id} did not complete within {timeout}s")
    
    def execute_fix(
        self, 
        fix: SecurityFix, 
        repo_url: str
    ) -> Dict[str, Any]:
        """
        Execute a security fix via Devin API.
        
        Returns: {session_id, outcome, pr_url, summary, confidence}
        """
        prompt = self._build_prompt(fix)
        
        try:
            # Create session
            session = self.create_session(prompt, repo_url)
            session_id = session["session_id"]
            
            # Poll for completion
            result = self.poll_session(session_id)
            
            # Extract structured output
            structured_output = result.get("structured_output", {})
            
            return {
                "session_id": session_id,
                "outcome": structured_output.get("outcome"),
                "pr_url": structured_output.get("pr_url"),
                "summary": structured_output.get("summary"),
                "confidence": structured_output.get("confidence"),
                "status": result.get("status"),
                "status_detail": result.get("status_detail")
            }
            
        except Exception as e:
            print(f"✗ Devin execution failed: {e}")
            raise
    
    def _build_prompt(self, fix: SecurityFix) -> str:
        """Build the prompt for Devin to fix a security issue."""
        return f"""Fix this security vulnerability in the repository:

Issue: {fix.title}
CVE: {fix.cve_id}
Severity: {fix.severity}
File: {fix.file_path}
Current Version: {fix.current_version}
Target Version: {fix.target_version}

Steps to follow:
1. Navigate to the repository and locate {fix.file_path}
2. Update the dependency version from {fix.current_version} to {fix.target_version}
3. If there are multiple requirement files (e.g., base.txt, development.txt), update all occurrences
4. Run `make requirements` to regenerate dependencies if available
5. Run the test suite to verify nothing breaks
6. If tests fail, attempt to fix the issues or downgrade to a compatible version
7. Open a pull request with your changes
8. Include CVE details and fix summary in the PR description

Required output format:
- outcome: "fixed" if successful, "blocked" if cannot fix, "partially_fixed" if partial success, "no_action_needed" if already fixed
- pr_url: URL of the created PR (if applicable)
- summary: Brief description of what was done
- confidence: "high", "medium", or "low" based on confidence in the fix"""