#!/usr/bin/env python3
import json
import os
import sys
import time
import datetime
import subprocess

TRACKER_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.session_tracker.json')

def load_tracker():
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE, 'r') as f:
            return json.load(f)
    return {"active_challenge": None, "sessions": {}}

def save_tracker(data):
    with open(TRACKER_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def format_time(seconds):
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m {seconds % 60}s"
    hours = minutes // 60
    return f"{hours}h {minutes % 60}m {seconds % 60}s"

def get_current_challenge():
    cwd = os.getcwd()
    if 'CryptoHack/Challenges' not in cwd and 'CryptoHack/Courses' not in cwd:
        print("[-] Error: You are not in a valid challenge or course directory.")
        sys.exit(1)
    
    if 'CryptoHack/Challenges' in cwd:
        rel_path = cwd.split("CryptoHack/Challenges/")[1]
    else:
        rel_path = cwd.split("CryptoHack/Courses/")[1]
        
    parts = rel_path.split('/')
    if len(parts) < 2:
        print("[-] Error: You are not in a valid challenge directory.")
        sys.exit(1)
    
    # E.g. "01. Introduction / 01. Challenges / 01. Finding Flags"
    # We want "01. Finding Flags"
    return parts[-1]

def git_commit(msg):
    base_dir = os.path.dirname(os.path.dirname(__file__))
    subprocess.run(['git', 'commit', '--allow-empty', '-m', msg], cwd=base_dir, capture_output=True)

def cmd_start():
    challenge = get_current_challenge()
    data = load_tracker()
    
    # Pause active if any
    active = data.get("active_challenge")
    if active and active != challenge:
        session = data["sessions"].get(active)
        if session and session["status"] == "running":
            elapsed = time.time() - session["last_start_timestamp"]
            session["total_accumulated_seconds"] += elapsed
            session["status"] = "paused"
            print(f"[*] Auto-paused '{active}' (Time spent so far: {format_time(session['total_accumulated_seconds'])})")
            git_commit(f"Paused solving: {active}")

    if challenge not in data["sessions"]:
        data["sessions"][challenge] = {
            "status": "running",
            "total_accumulated_seconds": 0,
            "last_start_timestamp": time.time()
        }
        print(f"[*] Started tracking time for '{challenge}'.")
        git_commit(f"Start solving: {challenge}")
    else:
        session = data["sessions"][challenge]
        if session["status"] == "completed":
            print(f"[*] Challenge '{challenge}' is already completed!")
            sys.exit(0)
        elif session["status"] == "running":
            print(f"[*] Session for '{challenge}' is already running!")
        else:
            session["status"] = "running"
            session["last_start_timestamp"] = time.time()
            print(f"[*] Resumed tracking time for '{challenge}'.")
            git_commit(f"Resumed solving: {challenge}")

    data["active_challenge"] = challenge
    save_tracker(data)

def cmd_pause():
    data = load_tracker()
    active = data.get("active_challenge")
    if not active:
        print("[-] No active session to pause.")
        sys.exit(1)
        
    session = data["sessions"][active]
    if session["status"] == "completed":
        print(f"[-] Session for '{active}' is already completed.")
        sys.exit(0)
    if session["status"] == "paused":
        print(f"[-] Session for '{active}' is already paused.")
        sys.exit(0)
        
    elapsed = time.time() - session["last_start_timestamp"]
    session["total_accumulated_seconds"] += elapsed
    session["status"] = "paused"
    
    print(f"[*] Paused '{active}'. Total time so far: {format_time(session['total_accumulated_seconds'])}.")
    git_commit(f"Paused solving: {active}")
    
    save_tracker(data)

def cmd_resume():
    challenge = get_current_challenge()
    data = load_tracker()
    
    if challenge not in data["sessions"]:
        print(f"[-] No session found for '{challenge}'. Use ch-start first.")
        sys.exit(1)
        
    session = data["sessions"][challenge]
    if session["status"] == "completed":
        print(f"[*] Challenge '{challenge}' is already completed!")
        sys.exit(0)
    if session["status"] == "running":
        print(f"[*] Session for '{challenge}' is already running!")
        sys.exit(0)
        
    # Auto-pause others
    active = data.get("active_challenge")
    if active and active != challenge:
        old_session = data["sessions"].get(active)
        if old_session and old_session["status"] == "running":
            elapsed = time.time() - old_session["last_start_timestamp"]
            old_session["total_accumulated_seconds"] += elapsed
            old_session["status"] = "paused"
            git_commit(f"Paused solving: {active}")
            
    session["status"] = "running"
    session["last_start_timestamp"] = time.time()
    data["active_challenge"] = challenge
    
    print(f"[*] Resumed '{challenge}'. Time already spent: {format_time(session['total_accumulated_seconds'])}.")
    git_commit(f"Resumed solving: {challenge}")
    save_tracker(data)

def cmd_end(is_solve=False):
    challenge = get_current_challenge()
    data = load_tracker()
    
    if challenge not in data["sessions"]:
        if is_solve:
            return ""
        print(f"[-] No active session found for '{challenge}'.")
        sys.exit(1)
        
    session = data["sessions"][challenge]
    
    if session["status"] == "completed" and is_solve:
        return "ALREADY_COMPLETED"
        
    if session["status"] == "running":
        elapsed = time.time() - session["last_start_timestamp"]
        session["total_accumulated_seconds"] += elapsed
        
    if is_solve:
        session["status"] = "completed"
    else:
        session["status"] = "paused"
        
    total_time = session["total_accumulated_seconds"]
    time_str = format_time(total_time)
    
    if data.get("active_challenge") == challenge:
        data["active_challenge"] = None
        
    if not is_solve:
        print(f"[*] Ended session for '{challenge}'. Total time spent: {time_str}.")
        git_commit(f"Ended session: {challenge} (Total time: {time_str})")
    
    save_tracker(data)
    return time_str

def cmd_status():
    data = load_tracker()
    active = data.get("active_challenge")
    if not active:
        print("[*] No active timer running.")
        sys.exit(0)
        
    session = data["sessions"][active]
    total = session["total_accumulated_seconds"]
    if session["status"] == "running":
        total += (time.time() - session["last_start_timestamp"])
        print(f"[*] ACTIVE: '{active}' (Time: {format_time(total)})")
    else:
        print(f"[*] PAUSED: '{active}' (Time: {format_time(total)})")

def get_total_time_for_category(category_name):
    # This is a helper used by github_sync.py to compute time spent across categories
    pass

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: session_manager.py [start|pause|resume|end|status]")
        sys.exit(1)
        
    cmd = sys.argv[1]
    if cmd == "start":
        cmd_start()
    elif cmd == "pause":
        cmd_pause()
    elif cmd == "resume":
        cmd_resume()
    elif cmd == "end":
        cmd_end(is_solve=False)
    elif cmd == "status":
        cmd_status()
    else:
        print("[-] Unknown command.")
