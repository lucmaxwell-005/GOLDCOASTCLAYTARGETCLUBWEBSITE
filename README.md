# Gold Coast Clay Target Club — website preservation

Authorised recovery of the existing public website for migration away from the
closing host. The preserved reference retains the site's appearance, wording,
navigation, documents and external service links. Future redesign and new
features require a separate brief.

## Current local build

On codex/committee-site, follow the [committee guide](docs/COMMITTEE-SITE.md)
to start the local site with the new crest and editing workspace. The static
preview below intentionally shows the preservation version.

## Planning background

Start with the [fillable committee sheet](docs/COMMITTEE.pdf), [requirements](docs/REQUIREMENTS.md),
[architecture options](docs/ARCHITECTURE.md) and [tasks](docs/TASKS.md).
Keep answers private. The reference tag is `preservation-reference-2026-12`.
No new platform, release or spending is approved.

## Recovery and verification

Start with [the restoration notes](docs/RESTORATION.md). The source inventory and
checksums are in [archive/inventory.json](archive/inventory.json). Read
[archive/failures.json](archive/failures.json) for unavailable source URLs.

Requires Python 3.10+ for the standard-library recovery/build/verification tools.
Node/npm are optional conveniences for the commands below. No package download
is needed to preview or verify this recovered website.

```powershell
npm run build
npm run check
npm run preview
```

Open http://127.0.0.1:4173. `site/` is the deployable directory; the archive and
scripts are not public website content. Cloudflare configuration is supplied
without making any production deployment or domain change.

This is a public-site recovery, not a WordPress database/PHP backup. Account
records, private data, publishing administration and unlinked files require an
export from the old host. Capture limitations must remain explicit.
