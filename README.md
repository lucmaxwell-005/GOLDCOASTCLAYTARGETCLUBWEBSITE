# Gold Coast Clay Target Club — website preservation

Authorised recovery of the existing public website for migration away from the
closing host. The current task preserves the site's appearance, wording,
navigation, documents and external service links. Future redesign and new
features require a separate brief.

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
