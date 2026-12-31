#!/bin/zsh
cd "$(dirname "$0")/web" && (sleep 1; open "http://localhost:8138/") & cd "$(dirname "$0")/web" && exec python3 -m http.server 8138 --bind 127.0.0.1
