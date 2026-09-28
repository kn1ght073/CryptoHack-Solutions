#!/usr/bin/env python3
import os
import sys
import argparse
import subprocess
import datetime
import time
import json
import urllib.request

def run_cmd(cmd, cwd=None, capture=False, exit_on_error=True):
    try:
        if capture:
            result = subprocess.run(cmd, check=True, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return result.stdout.decode('utf-8').strip()
        else:
            subprocess.run(cmd, check=True, shell=True, cwd=cwd)
            return ""
    except subprocess.CalledProcessError as e:
        if exit_on_error:
            print(f"Error running command '{cmd}':\n{e.stderr.decode('utf-8') if e.stderr else ''}")
            sys.exit(1)
        return ""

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

def is_setup(base_dir):
    return os.path.exists(os.path.join(base_dir, ".env")) and os.path.exists(os.path.join(base_dir, ".git"))

def send_webhook(webhook_url, message, total_solved=0, total_challenges=0):
    if not webhook_url: return
    try:
        # Strip the ✅ if it exists since we have a title now
        clean_msg = message.replace("✅ ", "")
        
        embed = {
            "title": "🎉 Challenge Solved!",
            "description": f"**{clean_msg}**",
            "color": 3066993, # Green color
            "fields": [
                {
                    "name": "Total Progress",
                    "value": f"{total_solved} / {total_challenges} challenges solved",
                    "inline": True
                }
            ],
            "footer": {
                "text": "CryptoHack Sync Automation"
            },
            "timestamp": datetime.datetime.utcnow().isoformat()
        }
        
        data = json.dumps({"embeds": [embed]}).encode('utf-8')
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'CryptoHack-Automation/1.0'
        }
        req = urllib.request.Request(webhook_url, data=data, headers=headers)
        urllib.request.urlopen(req)
    except Exception as e:
        print(f"[-] Webhook failed: {e}")

def setup_hooks(base_dir):
    zshrc = os.path.expanduser("~/.zshrc")
    hook_code = f"""
# CryptoHack Automation Aliases
alias ch-start="python3 '{base_dir}/Scripts/session_manager.py' start"
alias ch-end="python3 '{base_dir}/Scripts/session_manager.py' end"
alias ch-pause="python3 '{base_dir}/Scripts/session_manager.py' pause"
alias ch-resume="python3 '{base_dir}/Scripts/session_manager.py' resume"
alias ch-status="python3 '{base_dir}/Scripts/session_manager.py' status"
alias ch-submit="python3 '{base_dir}/Scripts/submit_flag.py'"
"""
    try:
        with open(zshrc, "a") as f:
            f.write(hook_code)
        print("✅ Terminal hooks successfully added to ~/.zshrc")
    except Exception as e:
        print(f"❌ Could not update ~/.zshrc: {e}")

def do_setup(base_dir):
    print("=== CryptoHack GitHub Sync Setup ===")
    
    try:
        subprocess.run("gh --version", check=True, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except:
        print("Error: GitHub CLI ('gh') is not installed. Please install it using 'brew install gh'.")
        sys.exit(1)

    try:
        gh_user = run_cmd("gh api user -q .login", capture=True)
        print(f"Authenticated as GitHub user: {gh_user}")
    except:
        print("You are not authenticated with GitHub CLI.")
        print("Please run 'gh auth login' first, then rerun this script.")
        sys.exit(1)

    print("\nLet's configure this repository locally so it doesn't affect your global Git settings.")
    git_name = input(f"Enter your Git Name (for commits) [{gh_user}]: ").strip() or gh_user
    git_email = input(f"Enter your Git Email [{gh_user}@users.noreply.github.com]: ").strip() or f"{gh_user}@users.noreply.github.com"
    
    repo_name = input("Enter Repository Name [CryptoHack-Solutions]: ").strip() or "CryptoHack-Solutions"
    
    privacy = input("Should the repository be private? (y/n) [y]: ").strip().lower()
    is_private = privacy != 'n'

    if not os.path.exists(os.path.join(base_dir, ".git")):
        print("Initializing local Git repository...")
        run_cmd("git init", cwd=base_dir)

    print("Setting local Git config...")
    run_cmd(f'git config --local user.name "{git_name}"', cwd=base_dir)
    run_cmd(f'git config --local user.email "{git_email}"', cwd=base_dir)
    run_cmd('git branch -M main', cwd=base_dir)

    print(f"\nCreating GitHub repository '{repo_name}' using 'gh' CLI...")
    visibility_flag = "--private" if is_private else "--public"
    
    try:
        existing_repos = run_cmd(f"gh repo list {gh_user} --json name -q '.[].name'", capture=True).split('\n')
        if repo_name in existing_repos:
            print(f"Repository '{repo_name}' already exists on GitHub. Linking remote...")
            run_cmd(f"git remote add origin https://github.com/{gh_user}/{repo_name}.git", cwd=base_dir, exit_on_error=False)
        else:
            run_cmd(f"gh repo create {repo_name} {visibility_flag} --source . --remote origin", cwd=base_dir, exit_on_error=False)
            print("GitHub repository created successfully!")
    except Exception as e:
        print("Continuing with existing repository link...")
            
    create_gitignore(base_dir)

    webhook_url = input("Enter Discord/Telegram Webhook URL (leave blank to skip): ").strip()
    ch_session = input("Enter CryptoHack CH_SESSION cookie token (required for flag submission/scraping): ").strip()
    
    hook_ans = input("Do you want to automatically set up terminal session hooks in ~/.zshrc? (y/n) [y]: ")
    if hook_ans.lower() != 'n':
        setup_hooks(base_dir)

    with open(os.path.join(base_dir, ".env"), "w") as f:
        f.write(f"GITHUB_USERNAME={gh_user}\n")
        f.write(f"REPO_NAME={repo_name}\n")
        if webhook_url:
            f.write(f"WEBHOOK_URL={webhook_url}\n")
        if ch_session:
            f.write(f"CH_SESSION={ch_session}\n")
        f.write(f"SETUP_COMPLETE=true\n")
        
    print("\nSetup complete! Your global git configs were NOT altered.")
    print("You can now use --manual or --auto-solve to sync your work.")

def create_gitignore(base_dir):
    gitignore_path = os.path.join(base_dir, ".gitignore")
    content = """# Ignore everything by default
*
# Do not ignore directories (so we can traverse them)
!*/

# Whitelist allowed folders and root files
!.gitignore
!README.md
!Challenges/**
!Courses/**
!Scripts/**

# Inside allowed directories, ignore these items
**/solve.py
**/flag.txt
__pycache__/
*.py[cod]
.DS_Store
.env
"""
    with open(gitignore_path, "w") as f:
        f.write(content)
    print("Updated .gitignore file to ignore unsolved templates.")

def is_solved(flag_path):
    if not os.path.exists(flag_path):
        return False
    with open(flag_path, "r") as f:
        content = f.read().strip()
    # Check if user has added a flag (any non-empty text)
    return bool(content)

def is_solve_script_modified(script_path):
    if not os.path.exists(script_path):
        return False
    with open(script_path, "r") as f:
        content = f.read().strip()
    return bool(content) and content != "#!/usr/bin/env python3"

def get_stats(base_dir):
    stats = {"Courses": {}, "Challenges": {}}
    total_challenges = 0
    total_solved = 0
    
    for root_dir in ["Challenges", "Courses"]:
        dir_path = os.path.join(base_dir, root_dir)
        if not os.path.exists(dir_path):
            continue
            
        for cat in os.listdir(dir_path):
            cat_path = os.path.join(dir_path, cat)
            if not os.path.isdir(cat_path):
                continue
                
            cat_total = 0
            cat_solved = 0
            
            subdirs = [d for d in os.listdir(cat_path) if os.path.isdir(os.path.join(cat_path, d))]
            for sub in subdirs:
                sub_path = os.path.join(cat_path, sub)
                
                if os.path.exists(os.path.join(sub_path, "flag.txt")):
                    cat_total += 1
                    if is_solved(os.path.join(sub_path, "flag.txt")):
                         cat_solved += 1
                else:
                    chal_dirs = [d for d in os.listdir(sub_path) if os.path.isdir(os.path.join(sub_path, d))]
                    for c_dir in chal_dirs:
                        if os.path.exists(os.path.join(sub_path, c_dir, "flag.txt")):
                            cat_total += 1
                            if is_solved(os.path.join(sub_path, c_dir, "flag.txt")):
                                cat_solved += 1

            if cat_total > 0:
                stats[root_dir][cat] = {"total": cat_total, "solved": cat_solved}
                total_challenges += cat_total
                total_solved += cat_solved
                
    return stats, total_solved, total_challenges

def calculate_hours_practiced(base_dir):
    tracker_path = os.path.join(base_dir, ".session_tracker.json")
    if not os.path.exists(tracker_path):
        return 0.0
        
    try:
        import json, time
        with open(tracker_path, "r") as f:
            data = json.load(f)
            
        total_seconds = 0
        for session in data.get("sessions", {}).values():
            total = session.get("total_accumulated_seconds", 0)
            if session.get("status") == "running":
                total += (time.time() - session.get("last_start_timestamp", time.time()))
            total_seconds += total
            
        return round(total_seconds / 3600.0, 2)
    except Exception:
        return 0.0

def generate_readme(base_dir, stats, total_solved, total_challenges):
    print("Generating dynamic README.md...")
    readme_path = os.path.join(base_dir, "README.md")
    
    hours = calculate_hours_practiced(base_dir)

    def sort_key(item):
        cat_name = item[0]
        try:
            return int(cat_name.split('.')[0])
        except:
            return 9999

    with open(readme_path, "w") as f:
        f.write("# CryptoHack Solutions\n\n")
        f.write(f"![Solved](https://img.shields.io/badge/Solved-{total_solved}%2F{total_challenges}-brightgreen) ")
        f.write(f"![Hours](https://img.shields.io/badge/Hours_Practiced-{hours}-blue)\n\n")
        f.write(f"**Total Progress:** {total_solved} / {total_challenges} solved\n\n")
        
        for section in ["Courses", "Challenges"]:
            if not stats[section]:
                continue
            f.write(f"## {section}\n")
            f.write("| Category | Progress |\n")
            f.write("|----------|----------|\n")
            for cat, data in sorted(stats[section].items(), key=sort_key):
                clean_name = cat.split('.', 1)[-1].strip()
                f.write(f"| {clean_name} | {data['solved']}/{data['total']} |\n")
            f.write("\n")
            
        f.write(f"*Auto-generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

def get_smart_commit_message(base_dir, fallback_msg, solve_time=""):
    status = run_cmd("git status --porcelain", cwd=base_dir, capture=True)
    if not status:
        return None
        
    lines = status.split('\n')
    modified_files = []
    for line in lines:
        if len(line) > 3:
            file_path = line[3:]
            if file_path.startswith('"') and file_path.endswith('"'):
                file_path = file_path[1:-1]
            modified_files.append(file_path)
            

    for file_path in modified_files:
        if file_path.startswith("Challenges/") or file_path.startswith("Courses/"):
            parts = file_path.split("/")
            if len(parts) >= 3:
                category = parts[1].split("-", 1)[-1].strip() if '-' in parts[1] else parts[1]
                challenge = parts[-2].split("-", 1)[-1].strip() if len(parts) > 3 and '-' in parts[-2] else parts[-2]
                
                msg = f"Solve: {category} -> {challenge}"
                if solve_time:
                    msg += f" (Time: {solve_time})"
                return msg
                
    return fallback_msg

def sync(base_dir, message, solve_time=""):
    stats, total_solved, total_challenges = get_stats(base_dir)
    generate_readme(base_dir, stats, total_solved, total_challenges)
    
    # 1. Ensure our new ignore rules are active
    create_gitignore(base_dir)
    
    # 2. Find and force-add any files that are ACTUALLY solved or edited
    print("Smart-staging active files...")
    for root_dir in ["Challenges", "Courses"]:
        dir_path = os.path.join(base_dir, root_dir)
        if not os.path.exists(dir_path):
            continue
        for root, dirs, files in os.walk(dir_path):
            if "flag.txt" in files:
                flag_path = os.path.join(root, "flag.txt")
                if is_solved(flag_path):
                    # Relative path for git
                    rel_path = os.path.relpath(flag_path, base_dir)
                    run_cmd(f'git add -f "{rel_path}"', cwd=base_dir)
                    
            if "solve.py" in files:
                solve_path = os.path.join(root, "solve.py")
                if is_solve_script_modified(solve_path):
                    rel_path = os.path.relpath(solve_path, base_dir)
                    run_cmd(f'git add -f "{rel_path}"', cwd=base_dir)

    # 3. Add everything else (README, Question.md, downloads)
    # Since solve.py and flag.txt are in .gitignore, this will NOT add the unmodified ones!
    run_cmd("git add .", cwd=base_dir)
    
    smart_msg = get_smart_commit_message(base_dir, message, solve_time)
    if not smart_msg:
        print("No meaningful changes to commit. Everything is up to date!")
        return

    print(f"Committing changes with message: '{smart_msg}'...")
    subprocess.run(["git", "commit", "-m", smart_msg], cwd=base_dir, check=False)
    
    print("Pushing to GitHub...")
    try:
        run_cmd("git push -u origin main", cwd=base_dir)
        print("✅ Successfully synced to GitHub!")
        
        env = load_env(base_dir)
        if "Solve:" in smart_msg:
            send_webhook(env.get("WEBHOOK_URL", ""), f"✅ {smart_msg}", total_solved, total_challenges)
    except:
        print("Failed to push. Please check your network connection.")

def main():
    base_dir = "/Users/jaishastri/Documents/CryptoHack"
    os.chdir(base_dir)

    parser = argparse.ArgumentParser(description="CryptoHack GitHub Sync")
    parser.add_argument("--setup", action="store_true", help="Run initial setup (local config & repo creation)")
    parser.add_argument("--manual", type=str, help="Commit with a custom manual message")
    parser.add_argument("--auto-solve", action="store_true", help="Silent commit triggered by solver")
    parser.add_argument("--solve-time", type=str, default="", help="Time taken to solve the challenge")

    args = parser.parse_args()

    if args.setup or not is_setup(base_dir):
        do_setup(base_dir)
        if not (args.manual or args.auto_solve):
            return

    if args.manual:
        sync(base_dir, f"Manual Sync: {args.manual}", args.solve_time)
    elif args.auto_solve:
        sync(base_dir, "Auto-Solve Backup", args.solve_time)
    else:
        sync(base_dir, f"Auto-sync update: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", args.solve_time)

if __name__ == "__main__":
    main()
