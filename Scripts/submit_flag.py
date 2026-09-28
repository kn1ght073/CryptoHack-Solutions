#!/usr/bin/env python3

import os
import sys
import re
import json
import urllib.request
import urllib.parse
import html as html_lib
import subprocess

# Constants
CATEGORY_MAP = {
    "introduction": "introduction",
    "general": "general",
    "symmetric ciphers": "aes",
    "mathematics": "maths",
    "rsa": "rsa",
    "diffie-hellman": "diffie-hellman",
    "elliptic curves": "ecc",
    "hash functions": "hashes",
    "crypto on the web": "web",
    "lattices": "post-quantum",
    "isogenies": "isogenies",
    "zkps": "zkp",
    "misc": "misc",
    "ctf archive": "ctf-archive"
}

def load_env(base_dir):
    env_vars = {}
    env_path = os.path.join(base_dir, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    env_vars[k] = v
    return env_vars

def run_solver(run_args):
    print(f"[*] Running solver: {' '.join(run_args)}")
    try:
        # Run the solver script and get the last line (assuming it's the flag)
        result = subprocess.run(run_args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        output = result.stdout.decode('utf-8').strip()
        if output:
            lines = output.split('\n')
            last_line = lines[-1].strip()
            print(f"[*] Output from solver:")
            print(output)
            confirm = input(f"\n[?] Do you want to submit '{last_line}' as the flag? [y/N] ")
            if confirm.lower() == 'y':
                return last_line
        else:
            print("[-] Solver produced no output.")
    except subprocess.CalledProcessError as e:
        print(f"[-] Solver script failed:\n{e.stderr.decode('utf-8')}")
    return None

def find_challenge_slug(category_dir, challenge_dir, session_token):
    cleaned_category = re.sub(r'^\d+\.\s*', '', category_dir).strip().lower()
    cat_url_path = CATEGORY_MAP.get(cleaned_category, cleaned_category)
    
    cleaned_challenge = re.sub(r'^\d+\.\s*', '', challenge_dir).strip()
    
    category_url = f"https://cryptohack.org/challenges/{cat_url_path}/"
    
    print(f"[*] Fetching category page: {category_url}")
    req = urllib.request.Request(category_url)
    req.add_header('Cookie', f"session={session_token}")
    
    try:
        response = urllib.request.urlopen(req)
        html = response.read().decode('utf-8')
    except Exception as e:
        print(f"[-] Error fetching category page: {e}")
        return None, None
        
    csrf_match = re.search(r'_csrf_token:\s*["\']([^"\']+)["\']', html)
    csrf_token = csrf_match.group(1) if csrf_match else None
    
    lines = html.split('\n')
    slug = None
    for i, line in enumerate(lines):
        if f'>{html_lib.escape(cleaned_challenge)}<' in line or f'>{cleaned_challenge}<' in line:
            for j in range(i, max(0, i-10), -1):
                m = re.search(r'data-challenge=["\']([^"\']+)["\']', lines[j])
                if m:
                    slug = m.group(1)
                    break
            if slug: break

    return slug, csrf_token

def main():
    cwd = os.getcwd()
    
    if 'CryptoHack/Challenges' not in cwd:
        print("[-] Error: Current directory does not look like a valid challenge folder.")
        sys.exit(1)
        
    base_dir = cwd.split("CryptoHack/")[0] + "CryptoHack"
    
    # Extract category and challenge dir names
    rel_path = cwd.split("CryptoHack/Challenges/")[1]
    parts = rel_path.split('/')
    if len(parts) < 2:
        print("[-] Error: Must be run from inside a specific challenge folder.")
        sys.exit(1)
        
    category_dir = parts[0]
    challenge_dir = parts[-1]
    
    # Check for --run argument
    flag_to_submit = None
    if len(sys.argv) > 1 and sys.argv[1] == '--run':
        # Default run script
        run_script = sys.argv[2] if len(sys.argv) > 2 else "solve.py"
        if not os.path.exists(run_script):
            print(f"[-] Error: Script {run_script} not found in current directory.")
            sys.exit(1)
            
        # Determine how to run it
        if run_script.endswith('.py'):
            flag_to_submit = run_solver(['python3', run_script])
        elif run_script.endswith('.js'):
            flag_to_submit = run_solver(['node', run_script])
        elif os.access(run_script, os.X_OK):
            flag_to_submit = run_solver(['./' + run_script])
        else:
            print("[-] Unknown script type. Trying as executable...")
            flag_to_submit = run_solver(['./' + run_script])
            
        if not flag_to_submit:
            print("[-] Submission cancelled.")
            sys.exit(0)
    else:
        # Check flag.txt
        if not os.path.exists("flag.txt"):
            print("[-] Error: flag.txt not found. Create it or use --run to execute a solver.")
            sys.exit(1)
            
        with open("flag.txt", "r") as f:
            flag_to_submit = f.read().strip()
            
    if not flag_to_submit:
        print("[-] Error: Flag is empty.")
        sys.exit(1)
        
    # Read session token
    env_vars = load_env(base_dir)
    session_token = env_vars.get("CH_SESSION")
    
    if not session_token:
        print("[-] Error: CH_SESSION token not found in .env")
        print(f"[*] Please create {os.path.join(base_dir, '.env')} with CH_SESSION=...")
        sys.exit(1)

    print(f"[*] Extracting challenge metadata for '{challenge_dir}'...")
    slug, csrf_token = find_challenge_slug(category_dir, challenge_dir, session_token)
    
    if not slug or not csrf_token:
        print("[-] Error: Could not resolve challenge slug or CSRF token from CryptoHack.")
        sys.exit(1)
        
    print(f"[*] Target slug: {slug}")
    print(f"[*] Submitting flag: {flag_to_submit}")
    
    submit_url = f"https://cryptohack.org/api/submit/{slug}.json"
    data = urllib.parse.urlencode({
        'flag': flag_to_submit,
        '_csrf_token': csrf_token
    }).encode('utf-8')
    
    req = urllib.request.Request(submit_url, data=data)
    req.add_header('Cookie', f"session={session_token}")
    
    try:
        response = urllib.request.urlopen(req)
        res_json = json.loads(response.read().decode('utf-8'))
        
        success = False
        if res_json.get('code'):
            # Failed or already solved
            msg = res_json.get('message', '')
            print(f"[-] {msg}")
            if "already solved" in msg.lower():
                success = True
        else:
            # Success!
            print("[+] Correct flag! Challenge solved.")
            success = True
            
        if success:
            # Sync to github
            try:
                print("[*] Syncing with GitHub...")
                sys.path.append(os.path.join(base_dir, "Scripts"))
                try:
                    import session_manager
                    time_str = session_manager.cmd_end(is_solve=True)
                except Exception:
                    time_str = ""
                    
                if time_str == "ALREADY_COMPLETED":
                    print("[*] Challenge is already marked as completed locally. Skipping GitHub sync.")
                    return
                    
                sync_script = os.path.join(base_dir, "Scripts", "github_sync.py")
                if os.path.exists(sync_script):
                    if time_str:
                        # Use manual sync with solve time
                        subprocess.run(["python3", sync_script, "--manual", f"Solve: {challenge_dir} in {time_str}"], cwd=base_dir, check=False)
                    else:
                        subprocess.run(["python3", sync_script, "--auto-solve"], cwd=base_dir, check=False)
            except Exception as e:
                print(f"[-] Error syncing to GitHub: {e}")
                
    except urllib.error.HTTPError as e:
        print(f"[-] HTTP Error {e.code}: {e.reason}")
    except Exception as e:
        print(f"[-] Unexpected error: {e}")

if __name__ == "__main__":
    main()
