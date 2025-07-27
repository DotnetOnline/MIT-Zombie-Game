#!/usr/bin/env python3
"""
Game Data Viewer - Access your remote session data
"""

import json
from firebase_data_tracker import firebase_tracker

def view_all_sessions():
    """Display all game sessions"""
    print("=== Retrieving Game Sessions ===")
    
    if not firebase_tracker.initialized:
        print("[ERROR] Firebase not available. Checking local files...")
        view_local_files()
        return
    
    sessions = firebase_tracker.get_all_sessions(limit=50)
    
    if not sessions:
        print("No sessions found.")
        return
    
    print(f"\n=== Found {len(sessions)} Game Sessions ===\n")
    
    for i, session in enumerate(sessions, 1):
        print(f"Session #{i}:")
        print(f"  ID: {session.get('session_id', 'Unknown')}")
        print(f"  Date: {session.get('created_at', 'Unknown')}")
        print(f"  Platform: {session.get('system_info', {}).get('platform', 'Unknown')}")
        print(f"  AI Uses: {len(session.get('ai_takeover_days', []))}")
        print(f"  Player Saves: {session.get('player_survivors_saved', 0)}")
        print(f"  AI Saves: {session.get('ai_survivors_saved', 0)}")
        print(f"  Zombie Accuracy: {session.get('zombies_squished_accurately', 0)}")
        print(f"  Days Played: {session.get('days_played', 0)}")
        print("-" * 50)

def view_analytics():
    """Display analytics summary"""
    print("\n=== Game Analytics Summary ===")
    
    if not firebase_tracker.initialized:
        print("[ERROR] Firebase not available for analytics")
        return
    
    analytics = firebase_tracker.get_analytics_summary()
    
    if 'error' in analytics:
        print(f"Error: {analytics['error']}")
        return
    
    print(f"Total Sessions: {analytics.get('total_sessions', 0)}")
    print(f"Completed Games: {analytics.get('completed_games', 0)}")
    print(f"Completion Rate: {analytics.get('completion_rate', 0):.1f}%")
    
    ai_stats = analytics.get('ai_usage', {})
    print(f"\nAI Usage:")
    print(f"  Average AI uses per session: {ai_stats.get('average_uses_per_session', 0):.1f}")
    print(f"  Sessions with no AI: {ai_stats.get('sessions_with_no_ai', 0)}")
    print(f"  Sessions with full AI (2 uses): {ai_stats.get('sessions_with_full_ai', 0)}")
    
    perf_stats = analytics.get('performance', {})
    print(f"\nPerformance:")
    print(f"  Avg player survivors saved: {perf_stats.get('avg_player_survivors_saved', 0):.1f}")
    print(f"  Avg AI survivors saved: {perf_stats.get('avg_ai_survivors_saved', 0):.1f}")
    print(f"  Avg zombie accuracy: {perf_stats.get('avg_zombie_accuracy', 0):.1f}")
    
    platforms = analytics.get('platforms', {})
    print(f"\nPlatforms:")
    for platform, count in platforms.items():
        print(f"  {platform}: {count} sessions")

def view_local_files():
    """View local JSON files if Firebase unavailable"""
    import os
    import glob
    
    json_files = glob.glob("game_session_*.json")
    
    if not json_files:
        print("No local session files found.")
        return
    
    print(f"Found {len(json_files)} local session files:")
    
    for file in sorted(json_files):
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            
            game_data = data.get('game_data', {})
            print(f"\nFile: {file}")
            print(f"  Session ID: {data.get('session_id', 'Unknown')}")
            print(f"  AI Uses: {len(game_data.get('ai_takeover_days', []))}")
            print(f"  Player Saves: {game_data.get('player_survivors_saved', 0)}")
            print(f"  AI Saves: {game_data.get('ai_survivors_saved', 0)}")
            
        except Exception as e:
            print(f"Error reading {file}: {e}")

def export_to_csv():
    """Export session data to CSV for analysis"""
    import csv
    from datetime import datetime
    
    if not firebase_tracker.initialized:
        print("[ERROR] Firebase not available for CSV export")
        return
    
    sessions = firebase_tracker.get_all_sessions(limit=1000)
    
    if not sessions:
        print("No sessions to export.")
        return
    
    filename = f"game_sessions_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'session_id', 'created_at', 'platform', 
            'ai_takeover_days', 'player_survivors_saved', 'ai_survivors_saved',
            'zombies_squished_accurately', 'player_removed_ai_survivors',
            'days_played', 'total_ai_uses'
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for session in sessions:
            writer.writerow({
                'session_id': session.get('session_id', ''),
                'created_at': str(session.get('created_at', '')),
                'platform': session.get('system_info', {}).get('platform', ''),
                'ai_takeover_days': str(session.get('ai_takeover_days', [])),
                'player_survivors_saved': session.get('player_survivors_saved', 0),
                'ai_survivors_saved': session.get('ai_survivors_saved', 0),
                'zombies_squished_accurately': session.get('zombies_squished_accurately', 0),
                'player_removed_ai_survivors': session.get('player_removed_ai_survivors', False),
                'days_played': session.get('days_played', 0),
                'total_ai_uses': session.get('total_ai_uses', 0)
            })
    
    print(f"[SUCCESS] Exported {len(sessions)} sessions to {filename}")

if __name__ == "__main__":
    print("Team-Why Game Data Viewer")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. View all sessions")
        print("2. View analytics summary") 
        print("3. Export to CSV")
        print("4. View local files")
        print("5. Exit")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == "1":
            view_all_sessions()
        elif choice == "2":
            view_analytics()
        elif choice == "3":
            export_to_csv()
        elif choice == "4":
            view_local_files()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")