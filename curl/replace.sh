#!/usr/bin/env bash
# Replace the person in a clip with one of your characters through eroq Replace Pro:
# upload the clip, start the edit, poll the job, download the MP4. Needs curl and jq (and ffmpeg to cut and convert).
#   export EROQ_API_KEY=eroq_sk_...
#   ./replace.sh dance.mp4 char:9c1e... [768p|1080p] ["the dancer on the left"]
#
# Replace Pro takes ONE continuous shot of 2-10 s at 24 fps (MP4 or MOV, 64 MB at most). With ffmpeg on the
# PATH the script cuts the first 10 s and converts them to 24 fps first. List your characters (free):
#   curl -sS https://eroq.ai/v1/characters -H "Authorization: Bearer $EROQ_API_KEY" | jq '.characters[] | {id, name}'
#
# POST /v1/videos/edits charges 30 credits a second at 768p (60 at 1080p; GET /v1/models has the live price)
# and answers 202 with a job id; GET /v1/videos/generations/{id} is free. A render that fails refunds itself.
# Use your own face, a fictional character or someone who has agreed (https://eroq.ai/legal/aup).
# Docs: https://eroq.ai/docs/video-edits
set -euo pipefail
: "${EROQ_API_KEY:?Set EROQ_API_KEY (see https://eroq.ai/docs/authentication)}"
API="${EROQ_API_URL:-https://eroq.ai}/v1"
CLIP="${1:?usage: ./replace.sh clip.mp4 char:<id> [768p|1080p] [\"who is replaced\"]}"
CHARACTER="${2:?usage: ./replace.sh clip.mp4 char:<id> [768p|1080p] [\"who is replaced\"]}"
RESOLUTION="${3:-768p}"
TARGET="${4:-}"
AUTH="Authorization: Bearer $EROQ_API_KEY"

fail_on_error() { if jq -e '.error' <<<"$1" >/dev/null 2>&1; then jq '.error' <<<"$1"; exit 1; fi; }

# 1. One shot of up to 10 s at 24 fps
if command -v ffmpeg >/dev/null; then
  workdir=$(mktemp -d)
  trap 'rm -rf "$workdir"' EXIT
  prepared="$workdir/source.mp4"
  ffmpeg -v error -y -i "$CLIP" -t 10 -vf fps=24 -c:v libx264 -crf 18 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -movflags +faststart "$prepared"
  CLIP="$prepared"
fi

# 2. Upload it (free within your plan's storage): the raw file as the body
uploaded=$(curl -sS "$API/uploads?filename=source.mp4" -H "$AUTH" -H "Content-Type: video/mp4" --data-binary "@$CLIP")
fail_on_error "$uploaded"
source="upload:$(jq -r '.file.id' <<<"$uploaded")"
echo "clip uploaded as $source"

# 3. Start the edit (this charges)
body=$(jq -n --arg source "$source" --arg character "$CHARACTER" --arg resolution "$RESOLUTION" --arg target "$TARGET" \
  '{model: "eroq-replace-pro", source: $source, sheets: [$character], resolution: $resolution}
   + (if $target == "" then {} else {targets: [$target]} end)')
started=$(curl -sS "$API/videos/edits" -H "$AUTH" -H "Content-Type: application/json" -d "$body")
fail_on_error "$started"
jq -r '"\(.model), \(.duration): \(.usage.credits_spent) credits spent, \(.usage.credits_remaining) left"' <<<"$started"
job=$(jq -r '.id' <<<"$started")

# 4. Poll until it lands
while :; do
  sleep 10
  state=$(curl -sS "$API/videos/generations/$job" -H "$AUTH")
  case "$(jq -r '.status' <<<"$state")" in
    succeeded)
      curl -sS -o replaced.mp4 "$(jq -r '.data[0].url' <<<"$state")"
      echo "saved replaced.mp4"
      break ;;
    failed)
      jq '.error' <<<"$state"; echo "credits refunded"; exit 1 ;;
    *)
      echo "$job: $(jq -r '.phase // .status' <<<"$state")" ;;
  esac
done
