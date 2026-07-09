#!/usr/bin/env python3
import os
import sys
import datetime
import argparse
import paramiko

# Configuration via environment keeps the script tied to this project, not to a hidden machine state.
HOST = os.environ.get("PORTFOLIO_DEPLOY_HOST", "138.16.225.102")
USER = os.environ.get("PORTFOLIO_DEPLOY_USER", "root")
KEY_FILE = os.path.expanduser(os.environ.get("PORTFOLIO_DEPLOY_KEY", "/Users/bul82/.ssh/catalog_zoj_vps"))
PROJECT_NAME = os.environ.get("PORTFOLIO_DEPLOY_PROJECT", "land-portfolio")
LOCAL_DIR = os.environ.get("PORTFOLIO_DEPLOY_LOCAL_DIR", "/Users/bul82/Documents/Land_Portfolio_v4")
ALLOWED_EXTS = (
    ".html",
    ".css",
    ".js",
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".svg",
    ".ico",
    ".woff",
    ".woff2",
)

def run_command_over_ssh(ssh_client, cmd):
    print(f"Running remote command: {cmd}")
    stdin, stdout, stderr = ssh_client.exec_command(cmd)
    exit_status = stdout.channel.recv_exit_status()
    out_text = stdout.read().decode().strip()
    err_text = stderr.read().decode().strip()
    if exit_status != 0:
        print(f"Command failed with exit code {exit_status}")
        if err_text:
            print(f"Error output:\n{err_text}")
    return exit_status, out_text, err_text

def upload_directory(sftp, local_dir, remote_dir, allowed_exts):
    for root, _, files in os.walk(local_dir):
        if ".git" in root.split(os.sep):
            continue
        rel_root = os.path.relpath(root, local_dir)
        remote_root = remote_dir if rel_root == "." else f"{remote_dir}/{rel_root}"
        try:
            sftp.mkdir(remote_root)
        except IOError:
            pass
        for f in files:
            if f.endswith(allowed_exts):
                local_path = os.path.join(root, f)
                remote_path = f"{remote_root}/{f}"
                print(f"Uploading: {os.path.relpath(local_path, LOCAL_DIR)} -> {remote_path}")
                sftp.put(local_path, remote_path)

def deploy():
    parser = argparse.ArgumentParser(description="Deploy static portfolio release")
    parser.add_argument("--yes", action="store_true", help="confirm upload to the configured server")
    args = parser.parse_args()
    if not args.yes:
        print("Dry stop: add --yes to deploy this folder to the configured server.")
        print(f"Local folder: {LOCAL_DIR}")
        print(f"Target: {USER}@{HOST} / project {PROJECT_NAME}")
        sys.exit(0)

    print("=== Land Portfolio VPS Deployment ===")
    
    # 1. Establish SSH connection bypassing the VPN
    print("\nConnecting to VPS using physical interface en0 routing bypass...")
    try:
        proxy = paramiko.ProxyCommand(f'nc -b en0 {HOST} 22')
        ssh = paramiko.SSHClient()
        ssh.load_system_host_keys()
        ssh.set_missing_host_key_policy(paramiko.RejectPolicy())
        
        # Load the private key
        pkey = paramiko.Ed25519Key.from_private_key_file(KEY_FILE)
        
        ssh.connect(
            hostname=HOST,
            username=USER,
            pkey=pkey,
            sock=proxy,
            timeout=15
        )
        print("Successfully connected to VPS SSH server!")
    except Exception as e:
        print(f"SSH connection failed: {e}")
        sys.exit(1)
        
    # 2. Create release directories
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    remote_base_dir = f"/var/www/landings/{PROJECT_NAME}"
    remote_release_dir = f"{remote_base_dir}/releases/{timestamp}"
    
    print(f"\nCreating release directory on server: {remote_release_dir}")
    run_command_over_ssh(ssh, f"mkdir -p {remote_release_dir}")
    
    # 3. Upload files via SFTP
    print("\nUploading project code and assets via SFTP...")
    try:
        sftp = ssh.open_sftp()
        
        upload_directory(sftp, LOCAL_DIR, remote_release_dir, ALLOWED_EXTS)
            
        sftp.close()
        print("All assets uploaded successfully!")
    except Exception as e:
        print(f"SFTP upload failed: {e}")
        ssh.close()
        sys.exit(1)
        
    # 4. Update symlink to point to the new release
    print("\nUpdating symlinks...")
    current_symlink = f"{remote_base_dir}/current"
    symlink_cmd = f"ln -sfn releases/{timestamp} {current_symlink}"
    exit_status, _, _ = run_command_over_ssh(ssh, symlink_cmd)
    
    if exit_status == 0:
        print(f"Deployment successful! Symlink updated: {current_symlink} -> releases/{timestamp}")
    else:
        print("Failed to update symlink on remote VPS.")
        ssh.close()
        sys.exit(1)
        
    # 5. Fix permissions for www-data
    print("\nSetting ownership permissions on remote server...")
    run_command_over_ssh(ssh, f"chown -R www-data:www-data {remote_base_dir}")
    
    print("\nStatic portfolio deployed. No app service restart required.")
        
    ssh.close()
    print("\n=== Land Portfolio VPS Deployment Completed Successfully! ===")
    print(f"Live URL: https://{HOST}/")
    print(f"Domain URL: https://bul82info.ru/")

if __name__ == "__main__":
    deploy()
