---
name: remote-ssh
description: "Use this skill whenever the user needs to connect to a remote Linux server via SSH to execute commands, upload files, or download files. Triggers include: any mention of 'SSH', 'remote server', 'login to', 'connect to server', 'upload to server', 'download from server', 'deploy to remote', 'run command on server', 'scp', 'sftp', or when the user provides an IP address with a request to perform operations. Also trigger when the user wants to install software, configure services, or manage files on a remote host they have credentials for."
---

# Remote SSH Operations

Execute commands, upload files, and download files on remote Linux servers via SSH using Python/Paramiko.

## Prerequisites

The target system must have Python and `paramiko` installed. If paramiko is missing, install it first:

```bash
pip install paramiko
```

## Usage

All operations use the bundled `scripts/ssh_client.py` script. It accepts subcommands via CLI arguments or environment variables.

### Connection Parameters

| Argument | Environment Variable | Description |
|----------|---------------------|-------------|
| `--host` | `SSH_HOST` | Remote server IP or hostname |
| `--port` | `SSH_PORT` | SSH port (default: 22) |
| `--user` | `SSH_USER` | SSH username |
| `--password` | `SSH_PASSWORD` | SSH password |

You can pass parameters as CLI arguments **or** set environment variables. Environment variables are useful when the shell has trouble parsing arguments (e.g., Git Bash on Windows).

### Execute Remote Command

**Using CLI arguments:**
```bash
python <skill-path>/scripts/ssh_client.py exec \
  --host 192.168.237.128 --user root --password 12345678 \
  --command "ls -la /tmp"
```

**Using environment variables:**
```bash
export SSH_HOST=192.168.237.128 SSH_USER=root SSH_PASSWORD=12345678
python <skill-path>/scripts/ssh_client.py exec --command "pip3 install flask"
```

Output is JSON with `stdout`, `stderr`, and `exit_code`.

### Upload File

```bash
export SSH_HOST=192.168.237.128 SSH_USER=root SSH_PASSWORD=12345678
python <skill-path>/scripts/ssh_client.py upload \
  --local ./app.py \
  --remote /opt/app/app.py
```

### Download File

```bash
export SSH_HOST=192.168.237.128 SSH_USER=root SSH_PASSWORD=12345678
python <skill-path>/scripts/ssh_client.py download \
  --remote /var/log/nginx/access.log \
  --local ./access.log
```

## Important Notes

- Remote paths should use Unix-style forward slashes (`/`)
- The script uses `AutoAddPolicy` for host keys (acceptable for lab/VM environments; for production, use `WarningPolicy` or manually verify host keys)
- Large file transfers will block until complete; there is no progress indicator
- If the connection fails, check that the SSH service is running on the target host

## Error Handling

Common errors and solutions:

- `Authentication failed`: Wrong password or username
- `No route to host` / `Connection refused`: Host unreachable or SSH not running
- `No such file`: Remote path does not exist (for download) or parent directory missing (for upload)
