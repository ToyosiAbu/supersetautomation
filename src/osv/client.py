import requests
from typing import List, Dict, Any, Optional
from datetime import datetime


class OSVClient:
    """Client for OSV.dev API to check for package vulnerabilities."""
    
    def __init__(self):
        self.base_url = "https://api.osv.dev"
        self.headers = {
            "Content-Type": "application/json"
        }
    
    def check_package_version(
        self, 
        package_name: str, 
        version: str, 
        ecosystem: str = "PyPI"
    ) -> List[Dict[str, Any]]:
        """
        Check if a specific package version has vulnerabilities.
        
        Returns: List of vulnerability entries
        """
        url = f"{self.base_url}/v1/query"
        payload = {
            "package": {
                "name": package_name,
                "ecosystem": ecosystem
            },
            "version": version
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("vulns", [])
        except requests.RequestException as e:
            print(f"OSV API error: {e}")
            return []
    
    def get_package_versions(
        self, 
        package_name: str, 
        ecosystem: str = "PyPI"
    ) -> List[str]:
        """
        Get all available versions for a package.
        
        Returns: List of version strings
        """
        url = f"{self.base_url}/v1/query"
        payload = {
            "package": {
                "name": package_name,
                "ecosystem": ecosystem
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Extract versions from the response
            versions = set()
            for vuln in data.get("vulns", []):
                for affected in vuln.get("affected", []):
                    for range_item in affected.get("ranges", []):
                        for event in range_item.get("events", []):
                            if "introduced" in event:
                                versions.add(event["introduced"])
                            if "fixed" in event:
                                versions.add(event["fixed"])
            
            return sorted(list(versions), reverse=True)
        except requests.RequestException as e:
            print(f"OSV API error: {e}")
            return []
    
    def find_safe_version(
        self, 
        package_name: str, 
        current_version: str, 
        target_version: str,
        ecosystem: str = "PyPI"
    ) -> Optional[str]:
        """
        Find the highest version >= target_version that has no vulnerabilities.
        
        Returns: Safe version string or None if no safe version found
        """
        # Get all versions between current and target
        all_versions = self.get_package_versions(package_name, ecosystem)
        
        # Filter versions >= target_version
        candidate_versions = [
            v for v in all_versions 
            if self._version_compare(v, target_version) >= 0
        ]
        
        # Check each candidate for vulnerabilities
        for version in candidate_versions:
            vulns = self.check_package_version(package_name, version, ecosystem)
            if not vulns:
                return version
        
        return None
    
    def get_vulnerability_details(self, vuln_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a specific vulnerability.
        
        Returns: Vulnerability details
        """
        url = f"{self.base_url}/v1/vulns/{vuln_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"OSV API error: {e}")
            return {}
    
    def _version_compare(self, v1: str, v2: str) -> int:
        """
        Compare two version strings.
        
        Returns: -1 if v1 < v2, 0 if equal, 1 if v1 > v2
        """
        try:
            # Simple version comparison (can be enhanced with packaging.version)
            v1_parts = [int(x) for x in v1.split('.')]
            v2_parts = [int(x) for x in v2.split('.')]
            
            for i in range(max(len(v1_parts), len(v2_parts))):
                v1_val = v1_parts[i] if i < len(v1_parts) else 0
                v2_val = v2_parts[i] if i < len(v2_parts) else 0
                
                if v1_val < v2_val:
                    return -1
                elif v1_val > v2_val:
                    return 1
            
            return 0
        except (ValueError, AttributeError):
            # Fallback to string comparison
            if v1 < v2:
                return -1
            elif v1 > v2:
                return 1
            return 0