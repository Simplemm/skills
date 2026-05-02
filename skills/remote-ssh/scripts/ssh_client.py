#!/usr/bin/env python3
"""SSH client for remote command execution and file transfer."""

import argparse
import json
import os
import sys

try:
    import paramiko
except ImportError:
    print("Error: paramiko is not installed. Run: pip install paramiko", file=sys.stderr)
    sys.exit(1)


def connect(host, port, user, password):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(hostname=host, port=port, username=user, password=password, timeout=10)
    return client


def cmd_exec(args):
    client = connect(args.host, args.port, args.user, args.password)
    try:
        stdin, stdout, stderr = client.exec_command(args.command)
        exit_code = stdout.channel.recv_exit_status()
        result = {
            "stdout": stdout.read().decode("utf-8", errors="replace"),
            "stderr": stderr.read().decode("utf-8", errors="replace"),
            "exit_code": exit_code,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        client.close()


def cmd_upload(args):
    client = connect(args.host, args.port, args.user, args.password)
    try:
        sftp = client.open_sftp()
        try:
            sftp.put(args.local, args.remote)
            print(json.dumps({"status": "success", "uploaded": args.remote}, ensure_ascii=False))
        finally:
            sftp.close()
    finally:
        client.close()


def cmd_download(args):
    client = connect(args.host, args.port, args.user, args.password)
    try:
        sftp = client.open_sftp()
        try:
            sftp.get(args.remote, args.local)
            print(json.dumps({"status": "success", "downloaded": args.local}, ensure_ascii=False))
        finally:
            sftp.close()
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser(description="Remote SSH client")
    parser.add_argument("--host", default=os.environ.get("SSH_HOST"), help="Remote host IP or hostname (or set SSH_HOST)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("SSH_PORT", "22")), help="SSH port (default: 22 or SSH_PORT)")
    parser.add_argument("--user", default=os.environ.get("SSH_USER"), help="SSH username (or set SSH_USER)")
    parser.add_argument("--password", default=os.environ.get("SSH_PASSWORD"), help="SSH password (or set SSH_PASSWORD)")

    sub = parser.add_subparsers(dest="command", required=True)

    p_exec = sub.add_parser("exec", help="Execute a remote command")
    p_exec.add_argument("--command", required=True, help="Command to run on remote host")

    p_up = sub.add_parser("upload", help="Upload a file via SFTP")
    p_up.add_argument("--local", required=True, help="Local file path")
    p_up.add_argument("--remote", required=True, help="Remote destination path")

    p_down = sub.add_parser("download", help="Download a file via SFTP")
    p_down.add_argument("--remote", required=True, help="Remote file path")
    p_down.add_argument("--local", required=True, help="Local destination path")

    args = parser.parse_args()

    try:
        if args.command == "exec":
            cmd_exec(args)
        elif args.command == "upload":
            cmd_upload(args)
        elif args.command == "download":
            cmd_download(args)
    except paramiko.AuthenticationException:
        print(json.dumps({"error": "Authentication failed. Check username and password."}), file=sys.stderr)
        sys.exit(1)
    except paramiko.SSHException as e:
        print(json.dumps({"error": f"SSH error: {e}"}), file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(json.dumps({"error": f"Connection/OS error: {e}"}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
