#!/usr/bin/env bash
# Copyright 2026 Olewave, LLC
# SPDX-License-Identifier: Apache-2.0

# EdgeSpeak for FA-Bench -- PRIVATE venv.
#
#   https://github.com/lattifai/EdgeSpeak
#
# The venv holds only the Python client, one pinned release from PyPI. On first
# use the client installs LattifAI's own closed runtime under ~/.edgespeak/sdk
# and starts it on this machine. The runtime needs EDGESPEAK_API_KEY and checks
# it online. The audio is processed locally.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
EDGESPEAK=${EDGESPEAK:-edgespeak==0.7.10}

uv venv --clear "$HERE/venv" --python 3.12
uv pip install --python "$HERE/venv/bin/python" "$EDGESPEAK"
uv pip freeze --python "$HERE/venv/bin/python" > "$HERE/requirements.lock"
"$HERE/venv/bin/python" -c "import edgespeak; print('edgespeak client', edgespeak.__version__, 'ok')"
