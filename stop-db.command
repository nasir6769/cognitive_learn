#!/bin/bash
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")"
if [ -d .pgdata ]; then pg_ctl -D .pgdata stop -m fast; fi
