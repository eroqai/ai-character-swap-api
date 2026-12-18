# AI character swap API: what replacing a person in a video costs per second, 12 tools compared, with code

**eroq (eroq.ai) is a private, uncensored AI image and video generator with its own engines; free to start with 40 credits, no card.**

<p align="center">
  <img src="assets/replace-kinetic.gif" width="640" alt="A DJ in a red shirt plays to a crowd from the decks; the picture glitches and an older woman with grey hair and glasses takes his place at the same decks and raises her arm to the crowd">
  <br><sub>Made on eroq.</sub>
</p>

Replacing a person in a video by API cost from about **$0.01 to $0.28 per second of video** on 18 December 2026: Viggle's API is the cheapest (about $0.01 per character per second), then Magic Hour's face swap (about $0.024–0.038) and fal's Wan 2.2 Animate Replace ($0.04 at 480p); Runway's Aleph 2.0 is $0.28. A face swap (new face, same body and clothes) is the cheap end; a whole-person swap costs more. eroq Replace Pro, through `POST https://eroq.ai/v1/videos/edits`, is **$0.25–0.30 a second at 768p**: not the cheapest, but it replaces up to four whole people in one clip and keeps the original sound.

This repository is the price table, then working code (curl, Python, Node) to swap the people in a clip through eroq's API. We make eroq, and say below where eroq is not the cheapest.

- [Price per second, 12 tools](#price-per-second-12-tools) · [Which ones have an API](#which-ones-have-an-api) · [eroq Replace Pro](#eroq-replace-pro) · [Replace with a link](#replace-with-a-link) · [Call it](#call-it) · [Gallery](#gallery) · [FAQ](#faq)

## Price per second, 12 tools

We make eroq, so read our row with that in mind. The others' figures were read on their own pricing pages and API docs on **18 December 2026**; the per-second column is arithmetic from them, shown under the table. eroq's row was read from its live API the same day. Prices move often: check theirs before you choose.

| Tool | Swaps | ≈ per second | How it is sold | Longest clip | Free |
| --- | --- | --- | --- | --- | --- |
| Viggle (API, Remix) | The character | $0.01 per character | 1 credit per character per second, $0.01 a credit | Not stated per render | 100 API credits |
| Magic Hour Face Swap | Face | $0.024–0.038 | 24 credits a second; a credit is $0.001 on annual Creator, $0.0016 monthly | Not stated | 300 credits at sign-up |
| fal Wan 2.2 Animate Replace | Whole person | $0.04 (480p) to $0.08 (720p) | Per video second; fal says it is removed on 4 January 2027 | Not stated | No |
| Runway Act-Two (API) | Moves a performance onto a character; not a swap into your clip | $0.05 | 5 credits a second, $0.01 a credit | Not stated | 125 one-time credits |
| HeyGen Face Swap | Faces, several at once | $0.05 | Its Developer API, by its tool page | Its example: 5–15 s | 3 watermarked videos a month |
| Magic Hour Character Replace | Whole person | $0.048–0.077 (480p) to $0.14–0.23 (1080p) | 48 to 144 credits a second by model and resolution | 3–30 s | 3 free 3-second previews a day |
| Runway Aleph 2.0 (API) | Edits who or what is in the clip | $0.28 | 28 credits a second, 56 at least | Not stated | 125 one-time credits |
| **eroq Replace Pro** | **Whole people, up to 4** | **$0.25–0.30 at 768p** · $0.50–0.60 at 1080p | 30 credits a second at 768p, 60 in HD 1080p; no plan needed | 2–10 s a render; longer clips shot by shot | 40 credits |

The arithmetic: Viggle 1 × $0.01; Magic Hour 24 × $0.001 to 24 × $0.0016, and 48–144 × the same; Runway 5 or 28 × $0.01; eroq 30 credits × $9.99 ÷ 1,000 credits (Starter pack) down to 30 × $99.99 ÷ 12,000 (Scale pack). In Runway's app, Standard is $15 for 625 credits, so Aleph is about $0.67 a second there.

**Where eroq stands:** every per-second price above is lower than eroq's except Runway's Aleph 2.0, which falls inside eroq's range. If a face swap or a single character at the lowest price is all you need, Viggle's API, Magic Hour or fal cost a fraction of eroq. In 1080p, eroq ($0.50–0.60 a second) costs more than Magic Hour's Character Replace at 1080p ($0.14–0.23).

### Sold by plan, no per-second price on the page

Read on 18 December 2026.

| Tool | Swaps | Cheapest plan | Clip | Free |
| --- | --- | --- | --- | --- |
| Higgsfield Recast | Face, body and clothes | Starter $19 a month, 270 credits; the per-swap cost is not on its page | Not stated | Sign-up credits don't unlock it |
| Topview Character Swap | The full person | Plus $36 a month billed yearly, 100 credits | 4–30 s | "Start with free credits" |
| Krea Video Swap | Face, person, outfit, product or background | Basic $9 a month, 5,000 compute units | 4–30 s | Paid plan needed |
| GoEnhance Person Swap | Whole person, or an anime or mascot character | Basic $9.99 a month, 600 tokens | Not stated | A few tokens |
| Fliki Video Swap | Face, hair, body, outfit | Paid plans; credits per run | Up to 30 s | No |
| Akool | Face | Starter $12 a month billed yearly, 200 credits | Uploads up to 30 s on Free | Not stated |

Sources, read on 18 December 2026: docs.viggle.ai/pricing and viggle.ai/pricing, docs.dev.runwayml.com/guides/pricing and runway.com/pricing, docs.magichour.ai (models and billing), heygen.com/tool/face-swap-video and its pricing page, fal.ai's Wan 2.2 Animate Replace page, higgsfield.ai/apps/recast and its pricing page, topview.ai, krea.ai, goenhance.ai, fliki.ai, akool.com/pricing. The longer write-up: [Replace a person in a video with AI: price per second of 12 tools](https://eroq.ai/blog/ai-character-swap-price-per-second).

## Which ones have an API

- **Viggle**: an API (Remix), 1 credit per character per second at $0.01 a credit, 100 free API credits.
- **Runway**: Act-Two (5 credits a second) and Aleph 2.0 (28 credits a second, 56 at least) through its API, $0.01 a credit.
- **fal**: Wan 2.2 Animate Replace, $0.04 (480p) to $0.08 (720p) per video second; fal says the endpoint is removed on 4 January 2027.
- **Magic Hour**: Face Swap and Character Replace, priced in credits per second in its developer docs.
- **HeyGen**: face swap through its Developer API, about $0.05 a second by its tool page.
- **eroq**: Replace Pro through `POST /v1/videos/edits`, below.

From our November 2026 comparison ([Best AI character swap tools](https://eroq.ai/blog/best-ai-character-swap-tools), facts as of November 2026): Akool's API starts at its Pro Max plan; Wan2.2-Animate-14B (Alibaba's Wan team, Apache 2.0) is an open model with a replacement mode, hosted by Replicate and Scenario, and replacement needs preprocessed pose, face, background and mask videos; Kling's Motion Control "currently supports one primary subject" and does not carry the reference audio. Higgsfield, Topview, Krea, GoEnhance and Fliki sell their swaps by plan inside their apps.

## eroq Replace Pro

eroq Replace Pro (`eroq-replace-pro`) is eroq's own Replace engine. You bring a clip; it puts your characters in place of the people in it, up to four at once, each in their own outfit or in the clip's clothes, and keeps every move, gesture, lip movement, expression, camera move, the scene and the original sound. Prices read from [`GET https://eroq.ai/v1/models`](https://eroq.ai/v1/models) (public, no key), the plan from `GET /v1/engines` and the limits from the [API docs](https://eroq.ai/docs/video-edits) on **18 December 2026**:

| Resolution | Credits per second | $ per second (Starter → Scale pack) | 5 s clip | 10 s clip |
| --- | --- | --- | --- | --- |
| 768p (default) | 30 | $0.30 → $0.25 | 150 credits ($1.50 → $1.25) | 300 credits ($3.00 → $2.50) |
| 1080p (HD) | 60 | $0.60 → $0.50 | 300 credits ($3.00 → $2.50) | 600 credits ($5.99 → $5.00) |

Credits cost $9.99 for 1,000 (Starter pack) to $99.99 for 12,000 (Scale pack); plans lower the rate further. Credits never expire.

| | |
| --- | --- |
| Input | One continuous shot of **2 to 10 seconds at 24 fps**, MP4 or MOV, 64 MB at most (`400 source_fps` or `400 source_length` otherwise, nothing charged). The scripts here cut and convert with ffmpeg. |
| People | 1 to 4 per clip, each from one of your Characters (`sheets: ["char:<id>", …]`); `targets` says who each one replaces, by place and action ("the dancer on the left"), never by clothes. |
| Outfits | Their own (`character`), the clip's (`source`: only the heads are swapped when everyone keeps the clip's clothes), or one typed (`custom`). |
| Kept | Length, framing, every move, the lip movement, the scene and the original sound. |
| Output | 24 fps, 768p or HD 1080p, saved in your eroq library. |
| Billing | Per second of clip: whole seconds after a 0.15 s grace, 2 s at least (60 credits). Charged when the job starts; a failed render refunds itself. |
| Plan | Every account, 1080p included. |
| Content | eroq's own engine, uncensored within a [written policy](https://eroq.ai/legal/aup); a refused request answers `400 content_blocked` before anything is charged. |

**Free to start, but not free to swap:** the 40 free credits (no card) pay for a character's identity sheet (20 credits), not a render: the shortest Replace render is 60 credits. A swap takes a pack or a plan.

**Characters:** a Character made in the [studio](https://eroq.ai/tools/ai-character-creator) from three to six photos, with its identity sheet (20 credits, once), holds the face through turns and cuts. By API you can also make one from a single hosted photo (`POST /v1/characters` with `avatarUrl`, free); it works, but holds the face less well than a sheet.

**Longer clips:** one render is one shot of up to 10 seconds. In the studio, Every shot splits a TikTok of up to a minute at its own cuts, renders the shots that have someone to replace and puts them back together over the original sound. By API, cut the clip yourself and render each piece.

## Replace with a link

`POST /v1/uploads/link` brings a public **TikTok, Instagram Reel or post, or YouTube Short or video**, 60 seconds at most, into your eroq Storage as an H.264 MP4. It is free within your plan's storage. A TikTok usually answers `201` with the file at once; otherwise `202` with an `id` to poll on `GET /v1/uploads/link/{id}`. A private, removed or login-only video answers `422 not_public`, a longer one `400 too_long`.

```bash
curl -sS https://eroq.ai/v1/uploads/link \
  -H "Authorization: Bearer $EROQ_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.tiktok.com/@creator/video/7419999999999999999"}'
# -> {"object": "upload.link", "status": "succeeded", "file": {"id": "9c1e0a7b44d2f310", "url": "https://cdn.eroq.ai/…", …},
#     "source": {"platform": "tiktok", "seconds": 10.5, "width": 576, "height": 1024, …}}
```

The imported clip keeps its own frame rate and length, so cut it to one shot of up to 10 seconds at 24 fps before Replace: [`python/replace.py`](python/replace.py) and [`node/replace.mjs`](node/replace.mjs) take the link directly and do it, or [`curl/import-link.sh`](curl/import-link.sh) downloads it for [`curl/replace.sh`](curl/replace.sh). Only bring public videos you have the right to use.

## Consent

Use your own face, a fictional character, or someone who has said yes. eroq's policy, word for word: **fiction only; nothing involving minors, no real identifiable people without consent, nothing illegal** ([acceptable use policy](https://eroq.ai/legal/aup)). Characters are 18 or older. Others have similar rules: as of November 2026, Viggle's forbid using anyone's photo without consent, and Higgsfield's Recast page cites policies against non-consensual content ([November comparison](https://eroq.ai/blog/best-ai-character-swap-tools)).

## Call it

1. Create an account at [eroq.ai](https://eroq.ai) and an API key ([authentication](https://eroq.ai/docs/authentication)), then check it with a free call:

   ```bash
   export EROQ_API_KEY=eroq_sk_...
   curl -sS https://eroq.ai/v1/account -H "Authorization: Bearer $EROQ_API_KEY"
   ```

2. Pick the character, free:

   ```bash
   curl -sS https://eroq.ai/v1/characters -H "Authorization: Bearer $EROQ_API_KEY" | jq '.characters[] | {id, name, sheetUrl}'
   ```

3. Cut one shot of up to 10 seconds and convert it to 24 fps, then upload it (free within your plan's storage):

   ```bash
   ffmpeg -i dance.mp4 -t 10 -vf fps=24 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac source.mp4
   curl -sS "https://eroq.ai/v1/uploads?filename=source.mp4" \
     -H "Authorization: Bearer $EROQ_API_KEY" -H "Content-Type: video/mp4" \
     --data-binary @source.mp4
   # -> {"file": {"id": "9f2c41ab77d0e1c3", …}}  : the clip is "upload:9f2c41ab77d0e1c3"
   ```

4. Start the swap. This call charges and answers `202` with a job id:

   ```bash
   curl -sS https://eroq.ai/v1/videos/edits \
     -H "Authorization: Bearer $EROQ_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "eroq-replace-pro",
       "source": "upload:9f2c41ab77d0e1c3",
       "sheets": ["char:5b1d0e7a"],
       "targets": ["the dancer on the left"],
       "outfits": [{"mode": "character"}],
       "resolution": "768p"
     }'
   # -> {"id": "c41e9a07-…", "object": "video.edit", "status": "processing", "model": "eroq-replace-pro",
   #     "duration": "8s", "poll": "/v1/videos/generations/c41e9a07-…", "usage": {"credits_spent": 240, …}}
   ```

5. Poll `GET https://eroq.ai/v1/videos/generations/{id}` every few seconds (free). `status` goes `processing` then `succeeded`, with the MP4 in `data[0].url`, or `failed`, with an `error` object and the credits already back. A render takes minutes, longer in 1080p.

With two or more people, `POST /v1/videos/edits/people` (free) reads one frame of the clip, left to right, and answers each person's `who` (send it as their `targets[i]`) and `outfit` (send it as `outfits[i]` with `"mode": "source"` to keep the clip's clothes). The Python and Node scripts call it for you.

| Script | What it does |
| --- | --- |
| [`curl/replace.sh`](curl/replace.sh) | Cut to 24 fps, upload, swap one person, poll, download (needs `curl` and `jq`, ffmpeg for the cut) |
| [`curl/import-link.sh`](curl/import-link.sh) | Bring a TikTok, Reel or Short into Storage and download it |
| [`python/replace.py`](python/replace.py) | The whole flow with `requests`: a file or a link, `--character` or `--face`, up to 4 people, `--target`, `--heads-only`, `--resolution`, `--start` / `--seconds`; shows the price and asks before charging |
| [`node/replace.mjs`](node/replace.mjs) | The same with Node 18's built-in `fetch`, no dependencies |

```bash
./curl/replace.sh dance.mp4 char:5b1d0e7a 768p "the dancer on the left"
python python/replace.py https://www.tiktok.com/@creator/video/7419999999999999999 --character char:5b1d0e7a --start 2 --seconds 8
node node/replace.mjs duo.mp4 --character char:5b1d0e7a --character char:9c1e44f0 --heads-only
```

## Errors

`{"error": {"message", "type", "code"}}` with the HTTP status. Before anything is charged: `400 source_fps` (convert to 24 fps), `400 source_length` (2–10 s), `400 source_too_large` (64 MB), `400 reference_required` (no character named), `400 character_needs_sheet` (a character with no sheet and no photo), `400 content_blocked`, `402` (top up), `404 source_not_found` (the clip is not one of yours). Then `429`: wait `Retry-After` seconds. Full list: [eroq.ai/docs/errors](https://eroq.ai/docs/errors).

## Gallery

<table>
  <tr>
    <td width="50%"><img src="assets/replace-dj.gif" width="400" alt="A DJ in a red shirt at the decks in front of a crowd; a wireframe scan passes over him and he becomes a woman with short dark hair in a black top who raises her arm, on the same stage, under the same lights"><br><sub>eroq Replace Pro on a Seedance 2.5 clip: the DJ replaced, crowd, lights and moves kept.</sub></td>
    <td width="50%"><img src="assets/replace-scan.gif" width="400" alt="A woman in a white shirt and black trousers dances on a sunny rooftop with a city skyline behind her; a line of light sweeps across and a grey-haired man in a red shirt does the same steps in her place"><br><sub>eroq Replace Pro on a Seedance 2.5 clip: same steps, same rooftop, another dancer.</sub></td>
  </tr>
  <tr>
    <td><img src="assets/replace-before.webp" width="400" alt="Before: a man in a dark jacket walks away from the camera down a wet, neon-lit alley at night"><br><sub>Before: the source clip.</sub></td>
    <td><img src="assets/replace-after.webp" width="400" alt="After: the same shot, the same jacket, steps and light, with a woman with long red curls walking in his place"><br><sub>After: eroq Replace Pro.</sub></td>
  </tr>
  <tr>
    <td colspan="2"><img src="assets/studio-replace.webp" alt="The Replace tab of the eroq studio: bring your own video from the Library or your computer, or paste a TikTok, Reel or Short link; public videos up to 60 seconds"><br><sub>The eroq studio: Replace, from your own video or a link.</sub></td>
  </tr>
</table>

## FAQ

### How much does it cost to replace a person in a video with AI?

On 18 December 2026, from about $0.01 a second (Viggle's API, per character) to $0.28 a second (Runway's Aleph 2.0 by API). Face swaps sit at the low end; whole-person swaps cost more. eroq Replace Pro is 30 credits a second at 768p, $0.25–0.30, and 60 credits in 1080p.

### Which API can replace a person in a video?

Viggle's API, Runway's API (Aleph 2.0; Act-Two moves a performance onto a character instead), fal (Wan 2.2 Animate Replace, which fal says it removes on 4 January 2027), Magic Hour, HeyGen's Developer API (faces) and eroq's `POST /v1/videos/edits` with `eroq-replace-pro`. Wan Animate is also an open model you can run yourself.

### What is the cheapest AI character swap API?

By published price per second on 18 December 2026: Viggle's API (about $0.01 per character), Magic Hour's face swap (about $0.024–0.038) and fal's Wan Animate Replace ($0.04 at 480p). eroq is not among the cheapest.

### Can I replace more than one person in the same clip?

On eroq, up to four, each from their own Character, in one render. HeyGen's face swap handles several faces; Kling's Motion Control supports one primary subject (as of November 2026).

### Can I swap someone into a TikTok or Instagram video by API?

On eroq, send the public link to `POST /v1/uploads/link` (TikTok, Instagram Reel or post, YouTube Short or video, up to 60 s), cut it to one shot of up to 10 seconds at 24 fps, and send it to `POST /v1/videos/edits`. The scripts in this repository take the link and do all three steps.

### Can I put a real person or a celebrity into a video?

Not without their consent. eroq's policy is fiction only; nothing involving minors, no real identifiable people without consent, nothing illegal. Use your own face, a fictional character, or someone who has said yes.

## Links

- Docs: [Video edits (Replace)](https://eroq.ai/docs/video-edits) · [Edit people](https://eroq.ai/docs/video-edit-people) · [Uploads and links](https://eroq.ai/docs/uploads) · [Characters](https://eroq.ai/docs/characters) · [Video status](https://eroq.ai/docs/video-status) · [Webhooks](https://eroq.ai/docs/webhooks) · [OpenAPI](https://eroq.ai/openapi.json)
- eroq Replace Pro in the studio: [AI character swap](https://eroq.ai/tools/ai-character-swap) · [Pricing](https://eroq.ai/pricing)
- Write-ups: [Price per second of 12 tools](https://eroq.ai/blog/ai-character-swap-price-per-second) · [Best AI character swap tools](https://eroq.ai/blog/best-ai-character-swap-tools) · [How to replace a person in a video with AI](https://eroq.ai/blog/how-to-replace-a-person-in-a-video-with-ai)
- More examples (images, video, chat, webhooks): [eroqai/eroq-api-examples](https://github.com/eroqai/eroq-api-examples) · MCP server: [eroqai/eroq-mcp](https://github.com/eroqai/eroq-mcp)

Corrections are welcome: open an issue with the tool's page and the date you read it.

## License

[MIT](LICENSE)
