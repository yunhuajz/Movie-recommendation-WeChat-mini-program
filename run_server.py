#!/usr/bin/env python3
"""
Django 开发服务器启动脚本，带端口管理功能。

功能:
1. 检测 8080 端口是否被占用
2. 如果被占用，自动终止占用进程
3. 启动 Django 服务器
4. 捕获 SIGINT 确保优雅关闭
"""

import os
import sys
import subprocess
import signal
import time
import platform

# Configuration
PORT = 8080
DJANGO_MANAGE_PY = os.path.join(os.path.dirname(__file__), "django", "mysite", "manage.py")


def is_port_in_use(port):
    """Check if a port is in use."""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('127.0.0.1', port))
            return False
        except socket.error:
            return True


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
            return False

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

        # Kill processes
        for pid in pids:
            try:
                subprocess.run(f'taskkill /PID {pid} /F', capture_output=True, shell=True)
                print(f"Terminated process with PID {pid}")
            except Exception as e:
                print(f"Failed to terminate PID {pid}: {e}")

        return len(pids) > 0

    except Exception as e:
        print(f"Error killing process on port {port}: {e}")
        return False


def kill_process_on_port_unix(port):
    """Kill process occupying the port on Unix-like systems."""
    try:
        result = subprocess.run(
            f"lsof -ti:{port}",
            capture_output=True,
            text=True,
            shell=True
        )

        if result.returncode != 0 or not result.stdout:
            return False

        pids = [int(pid) for pid in result.stdout.strip().split('\n') if pid.isdigit()]

        for pid in pids:
            try:
                os.kill(pid, signal.SIGKILL)
                print(f"Terminated process with PID {pid}")
            except ProcessLookupError:
                pass
            except Exception as e:
                print(f"Failed to terminate PID {pid}: {e}")

        return len(pids) > 0

    except Exception as e:
        print(f"Error killing process on port {port}: {e}")
        return False


def kill_process_on_port(port):
    """Kill process occupying the port."""
    if platform.system() == 'Windows':
        return kill_process_on_port_windows(port)
    else:
        return kill_process_on_port_unix(port)


def start_django_server():
    """Start Django development server."""
    print(f"Starting Django server on port {PORT}...")
    print(f"Manage.py path: {DJANGO_MANAGE_PY}")

    # Change to the directory containing manage.py
    django_dir = os.path.dirname(DJANGO_MANAGE_PY)

    try:
        process = subprocess.Popen(
            [sys.executable, 'manage.py', 'runserver', f'0.0.0.0:{PORT}'],
            cwd=django_dir,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if platform.system() == 'Windows' else 0
        )

        print(f"Django server started with PID {process.pid}")
        print(f"Access the server at http://127.0.0.1:{PORT}/")
        print("Press Ctrl+C to stop the server")

        # Wait for process
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\nReceived interrupt signal, shutting down...")
            # On Windows, we need to kill the process group
            if platform.system() == 'Windows':
                subprocess.run(f'taskkill /PID {process.pid} /T /F', capture_output=True, shell=True)
            else:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()

        print("Server stopped")

    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    print("=" * 60)
    print("Django Development Server Manager")
    print("=" * 60)

    # Check if manage.py exists
    if not os.path.exists(DJANGO_MANAGE_PY):
        print(f"Error: manage.py not found at {DJANGO_MANAGE_PY}")
        sys.exit(1)

    # Check if port is in use
    if is_port_in_use(PORT):
        print(f"Port {PORT} is in use. Attempting to free it...")
        if kill_process_on_port(PORT):
            print(f"Processes on port {PORT} terminated")
            time.sleep(1)  # Wait for port to be released
        else:
            print(f"Warning: Could not free port {PORT}")

        # Check again
        if is_port_in_use(PORT):
            print(f"Error: Port {PORT} is still in use")
            print("Please manually close the application using this port")
            sys.exit(1)
    else:
        print(f"Port {PORT} is available")

    # Start server
    start_django_server()


if __name__ == '__main__':
    main()
