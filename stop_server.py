#!/usr/bin/env python3
"""
强制释放 8080 端口的脚本。

使用方法:
    python stop_server.py
"""

import subprocess
import platform
import sys

PORT = 8080


def kill_process_on_port_windows(port):
    """Kill process occupying the port on Windows."""
    try:
        # Find PID using netstat
        result = subprocess.run(
            f'netstat -ano | findstr :{port}',
            capture_output=True,
            text=True,
            shell=True
        )

        if result.returncode != 0 or not result.stdout:
            print(f"No processes found on port {port}")
            return False

        print(f"Found processes on port {port}:")
        print(result.stdout)

        # Parse output to find PIDs
        pids = set()
        for line in result.stdout.strip().split('\n'):
            parts = line.split()
            if len(parts) >= 5:
                try:
                    pid = int(parts[-1])
                    if pid != 0:
                        pids.add(pid)
                except ValueError:
                    continue

        if not pids:
            print(f"Could not extract PID from netstat output")
            return False

        print(f"\nTerminating processes with PIDs: {', '.join(map(str, pids))}")

        # Kill processes
        for pid in pids:
            try:
                kill_result = subprocess.run(
                    f'taskkill /PID {pid} /F',
                    capture_output=True,
                    text=True,
                    shell=True
                )
                if kill_result.returncode == 0:
                    print(f"  ✓ Terminated process {pid}")
                else:
                    print(f"  ✗ Failed to terminate process {pid}: {kill_result.stderr}")
            except Exception as e:
                print(f"  ✗ Error terminating process {pid}: {e}")

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False


def kill_process_on_port_unix(port):
    """Kill process occupying the port on Unix-like systems."""
    try:
        # Find PID using lsof
        result = subprocess.run(
            f"lsof -ti:{port}",
            capture_output=True,
            text=True,
            shell=True
        )

        if result.returncode != 0 or not result.stdout:
            print(f"No processes found on port {port}")
            return False

        pids = [int(pid) for pid in result.stdout.strip().split('\n') if pid.isdigit()]

        if not pids:
            print(f"Could not extract PID")
            return False

        print(f"Terminating processes with PIDs: {', '.join(map(str, pids))}")

        import os
        import signal

        for pid in pids:
            try:
                os.kill(pid, signal.SIGKILL)
                print(f"  ✓ Terminated process {pid}")
            except ProcessLookupError:
                print(f"  ✗ Process {pid} not found")
            except PermissionError:
                print(f"  ✗ Permission denied to terminate process {pid}")
            except Exception as e:
                print(f"  ✗ Error terminating process {pid}: {e}")

        return True

    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    """Main entry point."""
    print("=" * 60)
    print("Port Release Utility")
    print("=" * 60)
    print(f"Target port: {PORT}\n")

    if platform.system() == 'Windows':
        success = kill_process_on_port_windows(PORT)
    else:
        success = kill_process_on_port_unix(PORT)

    if success:
        print(f"\n✓ Port {PORT} has been released")
    else:
        print(f"\n✗ Could not release port {PORT}")
        print("You may need to run this script with administrator privileges")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
