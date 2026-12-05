"""Run migration, web server and one supervised reconciliation process."""
import os
import signal
import subprocess
import sys
import time

stopping = False

def stop(signum, frame):
    global stopping
    stopping = True


def main():
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    subprocess.run([sys.executable, '-m', 'flask', '--app', 'app', 'upgrade-saas'], check=True)
    if stopping:
        return 0
    web = subprocess.Popen([sys.executable, '-m', 'gunicorn', 'app:app', '--bind', '0.0.0.0:' + os.getenv('PORT', '10000'), '--workers', '2', '--threads', '4'])
    worker = None
    try:
        while not stopping and web.poll() is None:
            if worker is None or worker.poll() is not None:
                worker = subprocess.Popen([sys.executable, '-u', 'wallet_worker.py'])
            time.sleep(2)
        return web.poll() or 0
    finally:
        children = [p for p in (worker, web) if p is not None]
        for p in children:
            if p.poll() is None:
                p.terminate()
        for p in children:
            try:
                p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()

if __name__ == '__main__':
    sys.exit(main())
