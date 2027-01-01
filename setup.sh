#!/bin/bash
# Installs what the tests and drawing tools need, inside this folder only (.tools and .venv). No sudo.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p .tools
if [ "$(uname)" = Linux ] && [ ! -x .tools/chrome-headless-shell-linux64/chrome-headless-shell ]; then
  v=$(curl -fsSL https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_STABLE)
  curl -fsSL "https://storage.googleapis.com/chrome-for-testing-public/$v/linux64/chrome-headless-shell-linux64.zip" -o .tools/c.zip
  python3 -m zipfile -e .tools/c.zip .tools; rm .tools/c.zip; chmod +x .tools/chrome-headless-shell-linux64/chrome-headless-shell
fi
if [ ! -d .tools/ws ]; then
  mkdir .tools/ws; curl -fsSL https://registry.npmjs.org/ws/-/ws-8.18.0.tgz | tar xz -C .tools/ws --strip-components=1
fi
if [ ! -x .venv/bin/pip ]; then
  python3 -m venv --without-pip .venv
  curl -fsSL https://bootstrap.pypa.io/get-pip.py -o .tools/get-pip.py; .venv/bin/python .tools/get-pip.py -q
fi
.venv/bin/pip install -q numpy pillow scipy; echo ready
