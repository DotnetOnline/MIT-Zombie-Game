"""
Remote Data Tracker for Game Session Data
Sends game session data to a remote server for global tracking
"""

import requests
import json
import uuid
import datetime
import platform
import os
from typing import Dict, Any, Optional

class RemoteDataTracker:
    def __init__(self):
        # Configure your remote endpoint here
        # For testing, using httpbin.org - replace with your actual server
        self.base_url = "https://httpbin.org/post"  # Replace with your actual endpoint
        
        # Alternative endpoints you can use:
        # self.base_url = "https://jsonplaceholder.typicode.com/posts"  # Testing
        # self.base_url = "https://your-server.com/api/game-data"  # Your actual server
        
        self.timeout = 10  # seconds
        
    def generate_session_id(self) -> str:
        """Generate a unique session identifier"""
        return str(uuid.uuid4())
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get basic system information for tracking"""
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "python_version": platform.python_version(),
            "timestamp": datetime.datetime.now().isoformat(),
        }
    
    def prepare_submission_data(self, game_data: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Prepare data for submission to remote server"""
        submission_data = {
            "session_id": session_id,
            "game_version": "1.0",  # Update this as needed
            "system_info": self.get_system_info(),
            "game_data": game_data
        }
        return submission_data
    
    def submit_game_data(self, game_data: Dict[str, Any], session_id: Optional[str] = None) -> bool:
        """
        Submit game data to remote server
        
        Args:
            game_data: The game data dictionary from scorekeeper.get_all_logged_data()
            session_id: Optional session ID, will generate one if not provided
            
        Returns:
            bool: True if submission successful, False otherwise
        """
        if session_id is None:
            session_id = self.generate_session_id()
        
        try:
            # Prepare the data
            submission_data = self.prepare_submission_data(game_data, session_id)
            
            print(f"Submitting game data for session: {session_id}")
            print(f"Data summary: {len(game_data.get('daily_stats', []))} daily stats, "
                  f"AI used on days {game_data.get('ai_takeover_days', [])}")
            
            # Submit to remote server
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'Team-Why-Game/1.0'
            }
            
            response = requests.post(
                self.base_url,
                json=submission_data,
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code in [200, 201]:
                print(f"[SUCCESS] Successfully submitted game data to remote server")
                print(f"   Session ID: {session_id}")
                return True
            else:
                print(f"[ERROR] Failed to submit data. Server responded with status {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False
                
        except requests.exceptions.Timeout:
            print(f"[ERROR] Timeout while submitting data to remote server")
            return False
        except requests.exceptions.ConnectionError:
            print(f"[ERROR] Connection error while submitting data to remote server")
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error while submitting data: {str(e)}")
            return False
    
    def submit_with_fallback(self, game_data: Dict[str, Any], session_id: Optional[str] = None) -> str:
        """
        Submit data with local fallback if remote fails
        
        Returns:
            str: The session ID used
        """
        if session_id is None:
            session_id = self.generate_session_id()
        
        # Try remote submission
        success = self.submit_game_data(game_data, session_id)
        
        if not success:
            # Fallback: save locally with session ID
            print("[FALLBACK] Remote submission failed, saving data locally as fallback...")
            filename = f"game_session_{session_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            try:
                submission_data = self.prepare_submission_data(game_data, session_id)
                with open(filename, 'w') as f:
                    json.dump(submission_data, f, indent=2)
                print(f"[SAVED] Data saved locally as: {filename}")
            except Exception as e:
                print(f"[ERROR] Failed to save local fallback: {e}")
        
        return session_id

# Global instance for easy access
remote_tracker = RemoteDataTracker()

def submit_game_session_data(scorekeeper) -> str:
    """
    Convenience function to submit game session data
    Tries Firebase first, then falls back to HTTP endpoint
    
    Args:
        scorekeeper: The game's scorekeeper instance
        
    Returns:
        str: The session ID used for this submission
    """
    # Try Firebase first (most reliable)
    try:
        from firebase_data_tracker import submit_game_session_data_firebase
        session_id = submit_game_session_data_firebase(scorekeeper)
        print(f"[INFO] Using Firebase for data storage")
        return session_id
    except ImportError:
        print(f"[INFO] Firebase not available, using HTTP endpoint")
        pass
    except Exception as e:
        print(f"[WARNING] Firebase failed ({e}), falling back to HTTP endpoint")
        pass
    
    # Fallback to HTTP endpoint
    game_data = scorekeeper.get_all_logged_data()
    session_id = remote_tracker.submit_with_fallback(game_data)
    return session_id

if __name__ == "__main__":
    # Test the remote data tracker
    print("Testing Remote Data Tracker...")
    
    # Create sample game data
    sample_data = {
        "ai_takeover_days": [5, 6],
        "daily_stats": [
            {"day": 1, "medicine": 10, "morale": 15, "agriculture": 20, "technology": 25, "defense": 30}
        ],
        "final_stats": {"medicine": 50, "morale": 55, "agriculture": 60, "technology": 65, "defense": 70},
        "player_removed_ai_survivors": False,
        "player_survivors_saved": 12,
        "ai_survivors_saved": 8,
        "zombies_squished_accurately": 15
    }
    
    # Test submission
    tracker = RemoteDataTracker()
    session_id = tracker.submit_with_fallback(sample_data)
    print(f"Test completed with session ID: {session_id}")