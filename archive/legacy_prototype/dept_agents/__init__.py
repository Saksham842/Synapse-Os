import os
import sys

# Ensure backend directory is on sys.path for app.* imports
_backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "synapseos-mvp", "backend"))
if os.path.exists(_backend_dir) and _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

# Also ensure workspace root is on sys.path so 'dept_agents' can be imported anywhere
_workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if os.path.exists(_workspace_dir) and _workspace_dir not in sys.path:
    sys.path.insert(0, _workspace_dir)

__version__ = "1.0.0"
