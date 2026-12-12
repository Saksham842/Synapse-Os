import os
import sys

# Ensure workspace root and backend directory are in sys.path when running pytest inside dept_agents/
workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
backend_dir = os.path.join(workspace_dir, "synapseos-mvp", "backend")

if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
