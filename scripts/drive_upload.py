import os
import sys
import subprocess
import time
import json

def get_drive_folder_info(folder_name, account, keyring):
    env = os.environ.copy()
    env["GOG_KEYRING_PASSWORD"] = keyring
    
    # 1. Search for folder
    cmd_ls = ["gog", "drive", "ls", "--account", account]
    res = subprocess.run(cmd_ls, env=env, capture_output=True, text=True)
    
    if res.returncode == 0:
        for line in res.stdout.splitlines():
            if folder_name in line:
                parts = line.split()
                fid = parts[0]
                flink = f"https://drive.google.com/drive/folders/{fid}"
                return fid, flink
                
    # 2. Create if not found
    cmd_mkdir = ["gog", "drive", "mkdir", folder_name, "--account", account]
    res_mkdir = subprocess.run(cmd_mkdir, env=env, capture_output=True, text=True)
    if res_mkdir.returncode == 0:
         for line in res_mkdir.stdout.splitlines():
             if "id" in line.lower():
                 fid = line.split()[-1]
                 flink = f"https://drive.google.com/drive/folders/{fid}"
                 return fid, flink
    return None, None

def upload_file(local_path, folder_id, account, keyring):
    env = os.environ.copy()
    env["GOG_KEYRING_PASSWORD"] = keyring
    cmd = ["gog", "drive", "upload", "--account", account, "--parent", folder_id, local_path]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return res.stdout

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
        
    # folder_name nên là PsychologicalCard/DD-MM-YYYY
    folder_name = sys.argv[1]
    file_path = sys.argv[2]
    account = "nguyenviet02.personal@gmail.com"
    keyring = "123"
    
    fid, flink = get_drive_folder_info(folder_name, account, keyring)
    if fid:
        upload_file(file_path, fid, account, keyring)
        print(json.dumps({"folder_id": fid, "folder_link": flink, "file": os.path.basename(file_path)}))
    else:
        sys.exit(1)
