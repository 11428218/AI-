#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI Paint Application Launcher
"""
import sys
import os

# Fix Windows encoding
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Import and run the main app
from ai_paint_app import main

if __name__ == "__main__":
    main()
