import warnings
from cryptography.utils import CryptographyDeprecationWarning

warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)

import paramiko
import sys

IPHONE_IP = input("Enter iPhone IP: ")
PORT = input("Enter Frida port (e.g., 6969): ")

PASSWORD = input("Enter root password (press Enter for default 'alpine'): ").strip()
if not PASSWORD:
    PASSWORD = "alpine"
    print("[*] Using default password: alpine")

USERNAME = "root"

PLIST_PATH = "/Library/LaunchDaemons/re.frida.server.plist"

PLIST_CONTENT = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
 "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>re.frida.server</string>

    <key>ProgramArguments</key>
    <array>
        <string>/usr/sbin/frida-server</string>
        <string>-l</string>
        <string>0.0.0.0:{PORT}</string>
    </array>

    <key>UserName</key>
    <string>root</string>

    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
"""

def run_cmd(client, cmd):
    stdin, stdout, stderr = client.exec_command(cmd)
    return stdout.read().decode(), stderr.read().decode()

try:
    print("[*] Connecting to iPhone...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(IPHONE_IP, username=USERNAME, password=PASSWORD)

    print("[*] Removing immutable flag (if any)...")
    run_cmd(ssh, f"chflags nouchg {PLIST_PATH}")

    print("[*] Writing new plist...")
    cmd = f"cat > {PLIST_PATH} << 'EOF'\n{PLIST_CONTENT}\nEOF"
    run_cmd(ssh, cmd)

    print("[*] Fixing permissions...")
    run_cmd(ssh, f"chown root:wheel {PLIST_PATH}")
    run_cmd(ssh, f"chmod 644 {PLIST_PATH}")

    print("[*] Restarting Frida daemon...")
    run_cmd(ssh, f"launchctl unload {PLIST_PATH}")
    run_cmd(ssh, f"launchctl load {PLIST_PATH}")

    print("[*] Verifying Frida process...")
    out, _ = run_cmd(ssh, "ps aux | grep frida-server")

    if "frida-server" in out:
        print(f"[+] SUCCESS: Frida running on port {PORT}")
    else:
        print("[!] Warning: Frida may not be running")

    print("\n[*] Connect using:")
    print(f"frida-ps -H {IPHONE_IP}:{PORT} -ai")

    ssh.close()

except Exception as e:
    print(f"[!] Error: {e}")
    sys.exit(1)