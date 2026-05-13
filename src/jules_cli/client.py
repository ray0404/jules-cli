import json
import logging
import urllib.request
import urllib.error

# --- ANSI Colors for Termux ---
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

API_BASE_URL = "https://jules.googleapis.com/v1alpha"

class JulesCLIError(Exception):
    """Base exception for jules-cli errors."""
    pass

class JulesClient:
    def __init__(self, api_key=None, access_token=None):
        self.api_key = api_key
        self.access_token = access_token
        if not self.access_token and not self.api_key:
            raise JulesCLIError(f"{Colors.FAIL}Authentication missing. Provide API key or Access Token.{Colors.ENDC}")

    def _request(self, method, endpoint, data=None):
        url = f"{API_BASE_URL}/{endpoint}"
        logging.debug(f"Request: {method} {url}")
        
        body = None
        if data:
            body = json.dumps(data).encode("utf-8")
            logging.debug(f"Payload: {json.dumps(data)}")

        # Build headers dynamically
        headers = {"Content-Type": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        elif self.api_key:
            headers["X-Goog-Api-Key"] = self.api_key

        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                resp_data = response.read().decode("utf-8")
                logging.debug(f"Response Status: {response.status}")
                return json.loads(resp_data) if resp_data else {}
        except urllib.error.HTTPError as e:
            error_content = e.read().decode("utf-8")
            logging.error(f"HTTP Error {e.code}: {error_content}")
            try:
                error_json = json.loads(error_content)
                msg = error_json.get("error", {}).get("message", "Unknown API error")
            except:
                msg = error_content or str(e)
            raise JulesCLIError(f"{Colors.FAIL}{msg}{Colors.ENDC}")
        except urllib.error.URLError as e:
            logging.error(f"URL Error: {str(e)}")
            raise JulesCLIError(f"{Colors.FAIL}Network Error: {str(e.reason)}{Colors.ENDC}")
        except Exception as e:
            logging.error(f"Unexpected request error: {str(e)}")
            raise JulesCLIError(f"{Colors.FAIL}Connection Error: {str(e)}{Colors.ENDC}")

    def get_sources(self):
        return self._request("GET", "sources")

    def create_session(self, prompt, source=None, branch=None, title="CLI Initiated Task"):
        payload = {
            "prompt": prompt,
            "automationMode": "AUTO_CREATE_PR",
            "title": title
        }
        
        if source:
            payload["sourceContext"] = {
                "source": source
            }
            if branch:
                payload["sourceContext"]["githubRepoContext"] = {
                    "startingBranch": branch
                }
        
        return self._request("POST", "sessions", data=payload)

    def list_sessions(self, page_size=10):
        return self._request("GET", f"sessions?pageSize={page_size}")

    def get_session(self, session_id):
        name = session_id if session_id.startswith("sessions/") else f"sessions/{session_id}"
        return self._request("GET", name)

    def approve_plan(self, session_id):
        name = session_id if session_id.startswith("sessions/") else f"sessions/{session_id}"
        return self._request("POST", f"{name}:approvePlan")

    def list_activities(self, session_id, page_size=30):
        name = session_id if session_id.startswith("sessions/") else f"sessions/{session_id}"
        return self._request("GET", f"{name}/activities?pageSize={page_size}")
