#!/usr/bin/env bash
# Bring a public TikTok, Instagram Reel or YouTube Short (60 s at most) into your eroq Storage and download it.
# Free within your plan's storage. Needs curl and jq.
#   export EROQ_API_KEY=eroq_sk_...
#   ./import-link.sh https://www.tiktok.com/@creator/video/7419999999999999999
#   ./replace.sh link.mp4 char:9c1e...      # cuts the first 10 s to 24 fps, then replaces
#
# POST /v1/uploads/link answers 201 with the file, or 202 with an id to poll on GET /v1/uploads/link/{id}.
# A private, removed or login-only video answers 422 not_public; a longer one 400 too_long.
# Only bring public videos you have the right to use. Docs: https://eroq.ai/docs/uploads
set -euo pipefail
: "${EROQ_API_KEY:?Set EROQ_API_KEY (see https://eroq.ai/docs/authentication)}"
API="${EROQ_API_URL:-https://eroq.ai}/v1"
LINK="${1:?usage: ./import-link.sh <TikTok, Instagram Reel or YouTube Short link>}"
AUTH="Authorization: Bearer $EROQ_API_KEY"

state=$(curl -sS "$API/uploads/link" -H "$AUTH" -H "Content-Type: application/json" -d "$(jq -n --arg url "$LINK" '{url: $url}')")
while :; do
  if jq -e '.error' <<<"$state" >/dev/null; then jq '.error' <<<"$state"; exit 1; fi
  [ "$(jq -r '.status' <<<"$state")" = "succeeded" ] && break
  sleep 3
  state=$(curl -sS "$API/uploads/link/$(jq -r '.id' <<<"$state")" -H "$AUTH")
done
jq -r '"imported \(.source.platform // "link"): \(.source.seconds // "?") s, as upload:\(.file.id)"' <<<"$state"
curl -sS -o link.mp4 "$(jq -r '.file.url' <<<"$state")"
echo "saved link.mp4"
