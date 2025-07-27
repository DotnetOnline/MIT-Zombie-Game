# Remote Data Server Setup Instructions

## Quick Start (Using Current Testing Setup)

The game is currently configured to send data to `httpbin.org/post` for testing. This will show you the data structure but won't store it permanently.

## Setting Up Your Own Data Collection Server

### Option 1: Simple Python Flask Server (Recommended for Development)

Create a simple server to collect your data:

```python
# simple_data_server.py
from flask import Flask, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)

# Create data directory if it doesn't exist
os.makedirs('game_data', exist_ok=True)

@app.route('/api/game-data', methods=['POST'])
def collect_game_data():
    try:
        data = request.json
        session_id = data.get('session_id', 'unknown')
        timestamp = datetime.now().isoformat()
        
        # Save to file
        filename = f"game_data/session_{session_id}_{timestamp.replace(':', '-')}.json"
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Received game data for session: {session_id}")
        print(f"Saved to: {filename}")
        
        return jsonify({"status": "success", "session_id": session_id}), 200
    
    except Exception as e:
        print(f"Error processing request: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("Starting game data collection server...")
    print("Data will be saved to ./game_data/ directory")
    app.run(host='0.0.0.0', port=5000, debug=True)
```

Run with: `python simple_data_server.py`

Then update `remote_data_tracker.py` line 20:
```python
self.base_url = "http://your-server-ip:5000/api/game-data"
```

### Option 2: Free Cloud Solutions

#### A. Using JSONBin.io (Free tier available)
1. Go to https://jsonbin.io/
2. Create a free account
3. Create a new bin
4. Update `remote_data_tracker.py`:
```python
self.base_url = "https://api.jsonbin.io/v3/b/YOUR_BIN_ID"
headers = {
    'Content-Type': 'application/json',
    'X-Master-Key': 'YOUR_API_KEY'
}
```

#### B. Using Firebase Firestore
1. Create a Firebase project
2. Set up Firestore database
3. Install: `pip install firebase-admin`
4. Update the tracker to use Firebase SDK

#### C. Using Railway/Heroku
Deploy the Flask server above to Railway (free) or Heroku.

### Option 3: Database Storage

For larger scale data collection, use a database:

```python
# database_server.py
from flask import Flask, request, jsonify
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('game_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS game_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE,
            timestamp TEXT,
            system_info TEXT,
            ai_takeover_days TEXT,
            daily_stats TEXT,
            final_stats TEXT,
            player_removed_ai_survivors BOOLEAN,
            player_survivors_saved INTEGER,
            ai_survivors_saved INTEGER,
            zombies_squished_accurately INTEGER
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/api/game-data', methods=['POST'])
def store_game_data():
    try:
        data = request.json
        game_data = data.get('game_data', {})
        
        conn = sqlite3.connect('game_data.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO game_sessions 
            (session_id, timestamp, system_info, ai_takeover_days, daily_stats, 
             final_stats, player_removed_ai_survivors, player_survivors_saved, 
             ai_survivors_saved, zombies_squished_accurately)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('session_id'),
            data.get('system_info', {}).get('timestamp'),
            json.dumps(data.get('system_info', {})),
            json.dumps(game_data.get('ai_takeover_days', [])),
            json.dumps(game_data.get('daily_stats', [])),
            json.dumps(game_data.get('final_stats', {})),
            game_data.get('player_removed_ai_survivors', False),
            game_data.get('player_survivors_saved', 0),
            game_data.get('ai_survivors_saved', 0),
            game_data.get('zombies_squished_accurately', 0)
        ))
        
        conn.commit()
        conn.close()
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
```

## Data Structure Being Sent

Each game session sends this data structure:

```json
{
  "session_id": "unique-uuid-here",
  "game_version": "1.0",
  "system_info": {
    "platform": "Windows",
    "platform_version": "10.0.19041",
    "python_version": "3.9.0",
    "timestamp": "2024-01-15T10:30:00"
  },
  "game_data": {
    "ai_takeover_days": [5, 6],
    "daily_stats": [
      {"day": 1, "medicine": 10, "morale": 15, "agriculture": 20, "technology": 25, "defense": 30},
      {"day": 2, "medicine": 15, "morale": 20, "agriculture": 25, "technology": 30, "defense": 35}
    ],
    "final_stats": {"medicine": 50, "morale": 55, "agriculture": 60, "technology": 65, "defense": 70},
    "player_removed_ai_survivors": false,
    "player_survivors_saved": 12,
    "ai_survivors_saved": 8,
    "zombies_squished_accurately": 15
  }
}
```

## Current Configuration

To change the server endpoint, edit `remote_data_tracker.py` line 20:

```python
# Current (testing):
self.base_url = "https://httpbin.org/post"

# Change to your server:
self.base_url = "https://your-domain.com/api/game-data"
```

## Testing Your Setup

Run the tracker directly to test:
```bash
python remote_data_tracker.py
```

This will send sample data to your configured endpoint.