#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI 入口：python build.py [--check] <slug>|all（详见 engine.py 文档串）。"""
import sys
from engine import main

if __name__ == "__main__":
    sys.exit(main())