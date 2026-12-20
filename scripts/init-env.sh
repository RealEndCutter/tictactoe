#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -e .env ]]; then
    echo ".env already exists"
    exit 0
fi

umask 077
tmp=$(mktemp .env.XXXXXXXX)
trap 'rm -f "$tmp"' EXIT
password=$(openssl rand -hex 32)
secret=$(openssl rand -hex 64)
sed -e "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$password/" \
    -e "s/^JWT_SECRET_KEY=.*/JWT_SECRET_KEY=$secret/" .env.example > "$tmp"
ln "$tmp" .env
echo ".env created"
