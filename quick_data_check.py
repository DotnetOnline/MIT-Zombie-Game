#!/usr/bin/env python3
"""
Quick check of Firebase data
"""

from firebase_data_tracker import firebase_tracker

print("=== Firebase Data Check ===")

if firebase_tracker.initialized:
    print("[SUCCESS] Firebase connected successfully")
    
    # Get sessions
    sessions = firebase_tracker.get_all_sessions(limit=10)
    print(f"\n[DATA] Found {len(sessions)} game sessions:")
    
    for i, session in enumerate(sessions, 1):
        print(f"\n  Session #{i}:")
        print(f"    ID: {session.get('session_id', 'Unknown')[:8]}...")
        print(f"    Date: {session.get('created_at', 'Unknown')}")
        print(f"    Platform: {session.get('system_info', {}).get('platform', 'Unknown')}")
        print(f"    AI Uses: {len(session.get('ai_takeover_days', []))}")
        print(f"    Player Saves: {session.get('player_survivors_saved', 0)}")
        print(f"    AI Saves: {session.get('ai_survivors_saved', 0)}")
    
    # Get analytics
    print(f"\n[ANALYTICS] Summary:")
    analytics = firebase_tracker.get_analytics_summary()
    print(f"  Total Sessions: {analytics.get('total_sessions', 0)}")
    print(f"  Completed Games: {analytics.get('completed_games', 0)}")
    print(f"  Completion Rate: {analytics.get('completion_rate', 0):.1f}%")
    
else:
    print("[ERROR] Firebase not connected")
    print("Your game data is being saved locally as JSON files.")