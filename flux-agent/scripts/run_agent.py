#!/usr/bin/env python3
"""Convenience script to run the agent."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.main import main

if __name__ == "__main__":
    main()
