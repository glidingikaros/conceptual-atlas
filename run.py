#!/usr/bin/env python3
"""Launch the Conceptual Atlas Local Bifocal Workbench (foreground, Ctrl-C to stop)."""
import argparse
import sys
import webbrowser
from pathlib import Path

from engine.workbench.server import DATA_DIR, WorkbenchApp, make_server


def main():
    ap = argparse.ArgumentParser(description='Run Conceptual Atlas Local Bifocal Workbench.')
    ap.add_argument('--port', type=int, default=5730)
    ap.add_argument('--live', action='store_true', help='Open live ~/kb/profile/interests.yaml instead of sandbox')
    ap.add_argument('--no-open', action='store_true', help='Do not auto-open browser tab')
    ap.add_argument('--corpus', default='freud', help='Initial corpus slug to open')
    ap.add_argument('--data-dir', type=Path, default=DATA_DIR)
    args = ap.parse_args()

    mode = 'live' if args.live else 'sandbox'
    app = WorkbenchApp(mode=mode, data_dir=args.data_dir)
    srv = make_server(app, '127.0.0.1', args.port)
    url = f'http://127.0.0.1:{args.port}/c/{args.corpus}'
    print(f'Conceptual Atlas Workbench running at {url} (interests mode: {mode.upper()}; Ctrl-C to stop)', flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print('\nStopping Workbench…')
    finally:
        srv.server_close()
        app.close()


if __name__ == '__main__':
    main()
