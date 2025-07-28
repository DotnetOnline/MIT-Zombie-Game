"""
Firebase Firestore Data Tracker for Game Session Data
Securely stores game data in Google Firebase Firestore
"""

import json
import uuid
import datetime
import platform
from typing import Dict, Any, Optional

# Try to import Firebase - will gracefully degrade if not available
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("[INFO] Firebase not installed. Run: pip install firebase-admin")

class FirebaseGameTracker:
    def __init__(self, credentials_path=None):
        """
        Initialize Firebase connection
        
        Args:
            credentials_path: Path to Firebase service account JSON file
                            If None, will try to use environment variable or default
        """
        self.db = None
        self.initialized = False
        
        if not FIREBASE_AVAILABLE:
            print("[ERROR] Firebase Admin SDK not available")
            return
        
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                if credentials_path:
                    # Use provided credentials file
                    cred = credentials.Certificate(credentials_path)
                    firebase_admin.initialize_app(cred)
                else:
                    # Try to find credentials file in current directory
                    import os
                    possible_files = ['firebase-credentials.json', 'serviceAccountKey.json', 'firebase-key.json']
                    found_creds = False
                    
                    for filename in possible_files:
                        if os.path.exists(filename):
                            print(f"[INFO] Found Firebase credentials: {filename}")
                            cred = credentials.Certificate(filename)
                            firebase_admin.initialize_app(cred)
                            found_creds = True
                            break
                    
                    if not found_creds:
                        # Try to use default credentials (from environment or service account)
                        firebase_admin.initialize_app()
            
            self.db = firestore.client()
            self.initialized = True
            print("[SUCCESS] Firebase Firestore initialized")
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize Firebase: {e}")
            print("[INFO] Make sure you have:")
            print("  1. Created a Firebase project")
            print("  2. Generated a service account key")
            print("  3. Downloaded the JSON credentials file")
            print("  4. Set GOOGLE_APPLICATION_CREDENTIALS environment variable")
    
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
    
    def submit_game_data(self, game_data: Dict[str, Any], session_id: Optional[str] = None) -> bool:
        """
        Submit game data to Firebase Firestore
        
        Args:
            game_data: The game data dictionary from scorekeeper.get_all_logged_data()
            session_id: Optional session ID, will generate one if not provided
            
        Returns:
            bool: True if submission successful, False otherwise
        """
        if not self.initialized:
            print("[ERROR] Firebase not initialized")
            return False
        
        if session_id is None:
            session_id = self.generate_session_id()
        
        try:
            # Prepare the document data
            doc_data = {
                'session_id': session_id,
                'timestamp': firestore.SERVER_TIMESTAMP,
                'created_at': datetime.datetime.now(),
                'system_info': self.get_system_info(),
                
                # Game data fields (flattened for easier querying)
                'ai_takeover_days': game_data.get('ai_takeover_days', []),
                'player_survivors_saved': game_data.get('player_survivors_saved', 0),
                'ai_survivors_saved': game_data.get('ai_survivors_saved', 0),
                'zombies_squished_accurately': game_data.get('zombies_squished_accurately', 0),
                'player_removed_ai_survivors': game_data.get('player_removed_ai_survivors', False),
                
                # JSON fields for complex data
                'daily_stats': game_data.get('daily_stats', []),
                'final_stats': game_data.get('final_stats', {}),
                
                # Additional behavioral metrics
                'game_duration_seconds': game_data.get('game_duration_seconds', 0),
                'ai_button_hover_count': game_data.get('ai_button_hover_count', 0),
                'daily_management_time': game_data.get('daily_management_time', []),
                'daily_recruitment_time': game_data.get('daily_recruitment_time', []),
                'daily_skips_and_saves': game_data.get('daily_skips_and_saves', []),
                'ai_decision_counts': game_data.get('ai_decision_counts', []),
                'final_score': game_data.get('final_score'),
                
                # Computed fields for easier analysis
                'total_ai_uses': len(game_data.get('ai_takeover_days', [])),
                'game_completed': game_data.get('final_stats') is not None,
                'days_played': len(game_data.get('daily_stats', [])),
            }
            
            # Store in Firestore
            doc_ref = self.db.collection('game_sessions').document(session_id)
            doc_ref.set(doc_data)
            
            print(f"[SUCCESS] Game data stored in Firebase Firestore")
            print(f"   Session ID: {session_id}")
            print(f"   Collection: game_sessions")
            print(f"   Document ID: {session_id}")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to store data in Firebase: {e}")
            return False
    
    def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a specific session's data"""
        if not self.initialized:
            return None
        
        try:
            doc_ref = self.db.collection('game_sessions').document(session_id)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            else:
                print(f"[INFO] Session {session_id} not found")
                return None
                
        except Exception as e:
            print(f"[ERROR] Failed to retrieve session: {e}")
            return None
    
    def get_all_sessions(self, limit: int = 100) -> list:
        """Retrieve all game sessions for analysis"""
        if not self.initialized:
            return []
        
        try:
            sessions = []
            query = self.db.collection('game_sessions').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
            
            for doc in query.stream():
                session_data = doc.to_dict()
                sessions.append(session_data)
            
            print(f"[INFO] Retrieved {len(sessions)} sessions from Firebase")
            return sessions
            
        except Exception as e:
            print(f"[ERROR] Failed to retrieve sessions: {e}")
            return []
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get summary statistics from all sessions"""
        if not self.initialized:
            return {}
        
        try:
            sessions = self.get_all_sessions(limit=1000)  # Get more for analytics
            
            if not sessions:
                return {"error": "No sessions found"}
            
            # Calculate analytics
            total_sessions = len(sessions)
            completed_games = sum(1 for s in sessions if s.get('game_completed', False))
            
            ai_usage_stats = [len(s.get('ai_takeover_days', [])) for s in sessions]
            player_saves = [s.get('player_survivors_saved', 0) for s in sessions]
            ai_saves = [s.get('ai_survivors_saved', 0) for s in sessions]
            zombie_accuracy = [s.get('zombies_squished_accurately', 0) for s in sessions]
            
            analytics = {
                'total_sessions': total_sessions,
                'completed_games': completed_games,
                'completion_rate': (completed_games / total_sessions * 100) if total_sessions > 0 else 0,
                
                'ai_usage': {
                    'average_uses_per_session': sum(ai_usage_stats) / len(ai_usage_stats) if ai_usage_stats else 0,
                    'sessions_with_no_ai': sum(1 for uses in ai_usage_stats if uses == 0),
                    'sessions_with_full_ai': sum(1 for uses in ai_usage_stats if uses == 2),
                },
                
                'performance': {
                    'avg_player_survivors_saved': sum(player_saves) / len(player_saves) if player_saves else 0,
                    'avg_ai_survivors_saved': sum(ai_saves) / len(ai_saves) if ai_saves else 0,
                    'avg_zombie_accuracy': sum(zombie_accuracy) / len(zombie_accuracy) if zombie_accuracy else 0,
                },
                
                'platforms': self._count_platforms(sessions),
                'last_updated': datetime.datetime.now().isoformat()
            }
            
            return analytics
            
        except Exception as e:
            print(f"[ERROR] Failed to generate analytics: {e}")
            return {"error": str(e)}
    
    def _count_platforms(self, sessions: list) -> Dict[str, int]:
        """Count sessions by platform"""
        platforms = {}
        for session in sessions:
            platform = session.get('system_info', {}).get('platform', 'Unknown')
            platforms[platform] = platforms.get(platform, 0) + 1
        return platforms

# Global instance for easy access
firebase_tracker = FirebaseGameTracker()

def submit_game_session_data_firebase(scorekeeper) -> str:
    """
    Convenience function to submit game session data to Firebase
    
    Args:
        scorekeeper: The game's scorekeeper instance
        
    Returns:
        str: The session ID used for this submission
    """
    if not firebase_tracker.initialized:
        print("[ERROR] Firebase not available, falling back to local storage")
        # Fall back to local storage
        import json
        session_id = str(uuid.uuid4())
        game_data = scorekeeper.get_all_logged_data()
        
        filename = f"game_session_{session_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump({
                'session_id': session_id,
                'timestamp': datetime.datetime.now().isoformat(),
                'game_data': game_data
            }, f, indent=2)
        
        print(f"[FALLBACK] Data saved locally as: {filename}")
        return session_id
    
    game_data = scorekeeper.get_all_logged_data()
    session_id = firebase_tracker.generate_session_id()
    
    success = firebase_tracker.submit_game_data(game_data, session_id)
    
    if not success:
        # Local fallback
        filename = f"game_session_{session_id}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump({
                'session_id': session_id,
                'timestamp': datetime.datetime.now().isoformat(),
                'game_data': game_data
            }, f, indent=2)
        print(f"[FALLBACK] Data saved locally as: {filename}")
    
    return session_id

if __name__ == "__main__":
    # Test the Firebase tracker
    print("Testing Firebase Game Tracker...")
    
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
    tracker = FirebaseGameTracker()
    if tracker.initialized:
        session_id = tracker.submit_game_data(sample_data)
        print(f"Test completed with session ID: {session_id}")
        
        # Test analytics
        analytics = tracker.get_analytics_summary()
        print(f"Analytics: {analytics}")
    else:
        print("Firebase not configured - test skipped")
        print("To set up Firebase:")
        print("1. Create a Firebase project at https://console.firebase.google.com/")
        print("2. Enable Firestore Database")
        print("3. Create a service account and download the JSON key")
        print("4. Set GOOGLE_APPLICATION_CREDENTIALS environment variable")
        print("5. Install Firebase: pip install firebase-admin")