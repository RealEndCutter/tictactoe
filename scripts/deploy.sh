#!/usr/bin/env bash
set -euo pipefail
umask 077
test -s .env
export APP_IMAGE="${1:?Expected a GHCR image}"
compose=(docker compose -f compose.next.yaml)
docker pull "$APP_IMAGE"
"${compose[@]}" up -d --wait --wait-timeout 90 postgres

mkdir -p backups
backup="backups/$(date -u +%Y%m%dT%H%M%SZ).dump"
# PostgreSQL credentials are expanded inside the container.
# shellcheck disable=SC2016
"${compose[@]}" exec -T postgres sh -ec \
    'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$backup.tmp"
mv "$backup.tmp" "$backup"

echo "Applying migrations"
"${compose[@]}" run -T --rm --no-deps migrate
echo "Starting $APP_IMAGE"
"${compose[@]}" up -d --no-build --no-deps --wait --wait-timeout 90 app
address=$("${compose[@]}" port app 8000)
echo "Checking HTTP on $address"
curl --fail --silent --show-error --max-time 10 "http://$address/" -o /dev/null
mv compose.next.yaml compose.yaml
sed -i '/^APP_IMAGE=/d' .env
printf '\nAPP_IMAGE=%s\n' "$APP_IMAGE" >> .env
docker compose ps

# Only rotate completed backups and release tags belonging to this project.
find backups -maxdepth 1 -type f -regextype posix-extended \
    -regex 'backups/[0-9]{8}T[0-9]{6}Z\.dump' -size +0c |
    sort -r | tail -n +8 | xargs -r rm --

repo=${APP_IMAGE%:*}
docker image ls --format '{{.Tag}}' "$repo" |
    awk -v active="${APP_IMAGE##*:}" '
        $0 != active && /^(v[0-9][0-9A-Za-z_.-]*|sha-[0-9a-f]+)$/ && ++n > 2
    ' | while read -r tag; do
        docker image rm "$repo:$tag"
    done
