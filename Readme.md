# iOS Frida Port Changer

A Python utility to automate the process of changing the default port for `frida-server` on jailbroken iOS devices. 

By default, Frida runs on port 27042, which is widely recognized and frequently targeted by anti-tampering or RASP (Runtime Application Self-Protection) mechanisms. Changing this port is a fundamental step in evading basic dynamic analysis detection during mobile application penetration testing.

## Features

- Establishes a secure SSH connection to your iOS device.
- Automates the modification of the Frida launch daemon (`re.frida.server.plist`).
- Configures `frida-server` to listen on a custom port of your choosing.
- Automatically handles file permissions and immutable flags.
- Reloads the `launchd` service without requiring a device reboot.
- Validates that the `frida-server` process is successfully running on the new port.

## Prerequisites

- A jailbroken iOS device (rootful environment).
- `frida-server` installed on the iOS device.
- OpenSSH installed and enabled on the iOS device.
- Python 3 installed on your host machine.
- Your host machine and iOS device must be on the same Wi-Fi network, or connected via USB with SSH tunneling configured.

## Installation

Clone or download this repository, then install the required Python dependencies:

```bash
pip install -r requirements.txt
```

### dependencies (requirements.txt)
```text
paramiko>=3.4.0
```

## Usage

Execute the script from your terminal:

```bash
python "iOS Frida Port Changer.py"
```

The interactive prompt will ask for:
1. The IP address of your iPhone.
2. The custom port you wish to assign to Frida (e.g., 49832).
3. The root SSH password for the iPhone (defaults to `alpine` if left blank).

## How It Works

Behind the scenes, the script performs the following operations:
1. Connects to the device via SSH as the `root` user.
2. Removes any immutable flags (`chflags nouchg`) from the launch daemon plist if they exist.
3. Rewrites `/Library/LaunchDaemons/re.frida.server.plist` to pass the custom port via the `-l 0.0.0.0:<PORT>` argument.
4. Restores correct file ownership (`root:wheel`) and permissions (`644`).
5. Unloads and reloads the modified plist via `launchctl` to restart the daemon.
6. Verifies the process is actively running via `ps aux`.

## Connecting to Frida

Once the port is successfully changed, you must specify the new host and port when using Frida tools.

### Wi-Fi Connection (Recommended)

To list running applications:
```bash
frida-ps -H <IPHONE_IP>:<PORT> -ai
```
*Example: `frida-ps -H 192.168.0.3:6969 -ai`*

To attach to a running application:
```bash
frida -H <IPHONE_IP>:<PORT> -n com.target.app
```

To spawn an application:
```bash
frida -H <IPHONE_IP>:<PORT> -f com.target.app --no-pause
```

### USB Connection (Optional)

If you prefer to connect over USB, you will need to forward the custom port using `iproxy`.

```bash
iproxy <PORT> <PORT>
frida-ps -H 127.0.0.1:<PORT> -ai
```
*Note: Using USB connections via environments like WSL can sometimes introduce instability. A direct Wi-Fi connection is generally more reliable.*

## Evasion and Stealth Guidelines

- **Avoid the Default Port:** The default port `27042` is a trivial indicator of compromise for anti-cheat and security SDKs.
- **Use High Ports:** Select randomized, high-numbered ports (e.g., between 30000 and 65000) to blend in with legitimate ephemeral traffic.
- **Bind to Localhost:** If you are strictly using a USB connection, modify the script to bind to `127.0.0.1:<PORT>` rather than `0.0.0.0:<PORT>`. This prevents the Frida server from being exposed to the local network.
- **Rename Artifacts:** For advanced evasion, consider renaming the `frida-server` executable binary and its corresponding launch daemon plist file.

## Troubleshooting

**Frida is not running:**
You can manually check the process list over SSH to see if the server crashed:
```bash
ps aux | grep frida
```

**Connection Refused / Timeout:**
- Verify the iPhone's IP address and ensure the chosen port is not blocked.
- Ensure the iPhone is unlocked and awake.
- Confirm that `frida-server` is actively running via SSH.

**SSH Authentication Failures:**
Ensure you can manually SSH into the device before running the script:
```bash
ssh root@<IPHONE_IP>
```

## Disclaimer

This tool is intended strictly for authorized security testing, vulnerability research, and educational purposes. Do not use this tool on devices, applications, or networks for which you do not have explicit permission.

## Author

Rakshith – Mobile Application Pentester
