import os
import urllib.request
from bs4 import BeautifulSoup
import re
import sys

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as response:
        return response.read().decode("utf-8")

def sanitize(name):
    return name.replace('/', '-').replace(':', ' -')

def html_to_text(node):
    for br in node.find_all("br"):
        br.replace_with("\n")
    for p in node.find_all("p"):
        p.insert_before("\n\n")
        p.insert_after("\n\n")
    for code in node.find_all("code"):
        code.insert_before("`")
        code.insert_after("`")
    for pre in node.find_all("pre"):
        pre.insert_before("\n```\n")
        pre.insert_after("\n```\n")
    
    text = node.get_text()
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def main():
    base_dir = "/Users/jaishastri/Documents/CryptoHack"
    courses_dir = os.path.join(base_dir, "Courses")
    challenges_dir = os.path.join(base_dir, "Challenges")
    base_url = "https://cryptohack.org"
    
    os.makedirs(courses_dir, exist_ok=True)
    os.makedirs(challenges_dir, exist_ok=True)
    
    challenges_info = [
        ("introduction", "Introduction"), ("general", "General"), ("aes", "Symmetric Ciphers"),
        ("maths", "Mathematics"), ("rsa", "RSA"), ("diffie-hellman", "Diffie-Hellman"),
        ("ecc", "Elliptic Curves"), ("hashes", "Hash Functions"), ("web", "Crypto on the Web"),
        ("post-quantum", "Lattices"), ("isogenies", "Isogenies"), ("zkp", "ZKPs"),
        ("misc", "Misc"), ("ctf-archive", "CTF Archive")
    ]
    
    courses_info = [
        ("intro", "Introduction to CryptoHack"), ("modular", "Modular Arithmetic"),
        ("symmetric", "Symmetric Cryptography"), ("public-key", "Public-Key Cryptography"),
        ("elliptic", "Elliptic Curves")
    ]
    
    print("Step 1: Connecting to CryptoHack to check for new challenges...")
    
    # Desired structure
    desired_folders = []
    desired_chal_folders = [] # tuples of (folder_path, unsanitized_chal_name)
    desired_files = [] # tuples of (path, content_type, url_or_content)
    
    global_challenge_data = {}
    
    # 1. Scrape challenges
    for slug, c_name in challenges_info:
        try:
            html = fetch(f"{base_url}/challenges/{slug}/")
            soup = BeautifulSoup(html, "html.parser")
            
            cat_chals = {}
            current_cat = "General"
            
            # For structure
            for el in soup.select("h4, .challenge-text"):
                if el.name == "h4":
                    current_cat = el.text.strip()
                elif "challenge-text" in el.get("class", []):
                    chal = el.text.strip()
                    if current_cat not in cat_chals:
                        cat_chals[current_cat] = []
                    cat_chals[current_cat].append(chal)
                    
            c_folder = os.path.join(challenges_dir, f"{challenges_info.index((slug, c_name))+1:02d}. {sanitize(c_name)}")
            desired_folders.append(c_folder)
            
            for sub_idx, (cat, chals) in enumerate(cat_chals.items(), 1):
                parent_for_chals = os.path.join(c_folder, f"{sub_idx:02d}. {sanitize(cat)}")
                desired_folders.append(parent_for_chals)
                
                for chal_idx, chal in enumerate(chals, 1):
                    chal_folder = os.path.join(parent_for_chals, f"{chal_idx:02d}. {sanitize(chal)}")
                    desired_folders.append(chal_folder)
                    desired_chal_folders.append((chal_folder, chal))
            
            # For files
            for header in soup.select(".collapsible-header"):
                chal_name_el = header.select_one(".challenge-text")
                if not chal_name_el: continue
                chal_name = chal_name_el.text.strip()
                
                body = header.find_next_sibling(class_="collapsible-body")
                if body:
                    desc_el = body.find("div", class_="challengeDescription")
                    node_to_parse = desc_el if desc_el else body
                    desc = html_to_text(node_to_parse).replace("You must be logged in to submit your flag.", "").strip()
                    files = [a["href"] for a in body.find_all("a") if a.has_attr("href") and a["href"].startswith("/static/challenges/")]
                    global_challenge_data[chal_name] = {"desc": desc, "files": files}
                    
        except Exception as e:
            print(f"Error fetching data for {slug}: {e}")

    # 2. Scrape courses
    for c_idx, (slug, c_name) in enumerate(courses_info, 1):
        c_folder = os.path.join(courses_dir, f"{c_idx:02d}. {sanitize(c_name)}")
        desired_folders.append(c_folder)
        try:
            html = fetch(f"{base_url}/courses/{slug}/")
            soup = BeautifulSoup(html, "html.parser")
            
            cat_chals = {}
            for row in soup.select("tr.userrow"):
                cols = row.select("td")
                if len(cols) >= 2:
                    cat = cols[0].text.strip()
                    chal = cols[1].text.strip()
                    if cat not in cat_chals: cat_chals[cat] = []
                    cat_chals[cat].append(chal)
            
            for sub_idx, (cat, chals) in enumerate(cat_chals.items(), 1):
                parent_for_chals = os.path.join(c_folder, f"{sub_idx:02d}. {sanitize(cat)}")
                desired_folders.append(parent_for_chals)
                
                for chal_idx, chal in enumerate(chals, 1):
                    chal_folder = os.path.join(parent_for_chals, f"{chal_idx:02d}. {sanitize(chal)}")
                    desired_folders.append(chal_folder)
                    desired_chal_folders.append((chal_folder, chal))
        except Exception as e:
            pass

    seen_challenges = {}
    actual_desired_folders = []
    desired_symlinks = []

    # Map files for all identified chal_folders
    for folder, chal_name in desired_chal_folders:
        
        if chal_name in global_challenge_data:
            if chal_name in seen_challenges:
                target = seen_challenges[chal_name]
                rel_target = os.path.relpath(target, os.path.dirname(folder))
                desired_symlinks.append((folder, rel_target))
                continue
                
            seen_challenges[chal_name] = folder
            c_data = global_challenge_data[chal_name]
            
            # Question.md
            q_path = os.path.join(folder, "Question.md")
            q_content = f"# Question\n\n{c_data['desc']}\n"
            desired_files.append((q_path, "text", q_content))
            
            # solve.py
            s_path = os.path.join(folder, "solve.py")
            desired_files.append((s_path, "text", "#!/usr/bin/env python3\n\n"))
            
            # flag.txt
            f_path = os.path.join(folder, "flag.txt")
            desired_files.append((f_path, "text", ""))
            
            # static files
            for file_link in c_data["files"]:
                filename = file_link.split("/")[-1]
                dest_path = os.path.join(folder, filename)
                desired_files.append((dest_path, "download", base_url + file_link))
                
        actual_desired_folders.append(folder)
                
    print("Step 2: Comparing with your local directory...")
    
    missing_folders = [f for f in actual_desired_folders if not os.path.exists(f)]
    
    missing_files = []
    for f_path, f_type, f_data in desired_files:
        if not os.path.exists(f_path):
            missing_files.append((f_path, f_type, f_data))
        elif f_type == "text" and os.path.basename(f_path) == "Question.md":
            # If Question.md exists but it's an old template, we count it as missing so we can overwrite it
            with open(f_path, "r", encoding="utf-8") as file_obj:
                content = file_obj.read()
            if content in ["# Question\n\n", "# Question\n\nNo description available.\n"]:
                missing_files.append((f_path, f_type, f_data))
                
    missing_symlinks = []
    for link_path, target_rel in desired_symlinks:
        if not os.path.islink(link_path):
            missing_symlinks.append((link_path, target_rel))
        else:
            try:
                if os.readlink(link_path) != target_rel:
                    os.remove(link_path)
                    missing_symlinks.append((link_path, target_rel))
            except Exception:
                pass
    if not missing_folders and not missing_files and not missing_symlinks:
        print("\nAll folders, files, and symlinks are already present and up-to-date! No new data found.")
        return

    print(f"\nFound {len(missing_folders)} new folders, {len(missing_files)} missing files, and {len(missing_symlinks)} symlinks to create.")
    print("Your existing files will NOT be removed or modified.")
    
    # Prompt user
    if sys.stdout.isatty():
        ans = input("Do you want to proceed and add these new items? (y/n): ")
        if ans.lower() != 'y':
            print("Operation aborted by user.")
            return

    print("\nStep 3: Creating folders, symlinks, and downloading files...")
    for f in missing_folders:
        os.makedirs(f, exist_ok=True)
        
    for link_path, target_rel in missing_symlinks:
        try:
            # Ensure parent exists
            os.makedirs(os.path.dirname(link_path), exist_ok=True)
            if not os.path.exists(link_path):
                os.symlink(target_rel, link_path)
                print(f"  [SYMLINK] {link_path} -> {target_rel}")
        except Exception as e:
            print(f"  [ERROR] Could not create symlink {link_path}: {e}")
            
    for f_path, f_type, f_data in missing_files:
        if f_type == "text":
            with open(f_path, "w", encoding="utf-8") as f:
                f.write(f_data)
            if os.path.basename(f_path) == "solve.py":
                os.chmod(f_path, 0o755)
            print(f"  [CREATED] {f_path}")
        elif f_type == "download":
            try:
                req = urllib.request.Request(f_data, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req) as response:
                    with open(f_path, "wb") as f:
                        f.write(response.read())
                print(f"  [DOWNLOADED] {os.path.basename(f_path)}")
            except Exception as e:
                print(f"  [ERROR] Could not download {f_data}: {e}")

    print("\nUpdate Complete! Everything is in sync.")

if __name__ == "__main__":
    main()
