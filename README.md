# TruePrivacy test sites

Two small sites for testing TruePrivacy. No installs needed beyond Python 3.

| Site | Folder | Port | Use |
|---|---|---|---|
| Cookie banner test site | `cookie-site/` | 8080 | Scan and banner testing |
| Vendor test site | `vendor-site/` | 8081 | Vendor website, privacy policy and API that receives requests |

## Run locally

```bash
python3 -m http.server 8080 --directory cookie-site
python3 vendor-site/server.py        # in a second terminal
```

Open http://localhost:8080 and http://localhost:8081.

## Cookie site

1. In TruePrivacy go to Consents → Cookie Banner and copy your banner script key.
2. Replace `YOUR_KEY` in every `cookie-site/*.html` file. Do not commit your real key to a public repo.
   `sed -i 's/YOUR_KEY/your-real-key/' cookie-site/*.html`
3. Run a scan against the public URL (see below).

The site loads Google Analytics, Meta Pixel, Hotjar, LinkedIn Insight and a YouTube embed, with fake IDs, and sets first-party cookies. `login.html` accepts any password and sets an `auth_token` cookie, for scans that log in first.

## Vendor site

1. In TruePrivacy add a vendor with this site's public URL as the website, and `/privacy.html` as the privacy policy.
2. Under the vendor's API forwarding, enter `https://<vendor-tunnel-url>/dsr`.
3. Send a request to the vendor. It appears at `/dsr/requests` with the exact payload TruePrivacy sent.

Optional: `VENDOR_TOKEN=secret python3 vendor-site/server.py` requires `Authorization: Bearer secret` on `POST /dsr`.

## Make them public with Cloudflare quick tunnels

Install `cloudflared` once (Linux):

```bash
curl -L -o cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared.deb
```

Run one tunnel per site, each in its own terminal:

```bash
cloudflared tunnel --url http://localhost:8080   # cookie site
cloudflared tunnel --url http://localhost:8081   # vendor site
```

Each prints a `https://<random>.trycloudflare.com` address. It changes every time the tunnel restarts, so update the URL in TruePrivacy after a restart. For a fixed address you need a free Cloudflare account, a domain, and a named tunnel.

## Push to GitHub

```bash
git init && git add . && git commit -m "TruePrivacy test sites"
gh repo create trueprivacy-test-sites --public --source=. --push
```

Without the GitHub CLI, create an empty public repo on github.com, then:

```bash
git remote add origin https://github.com/<you>/trueprivacy-test-sites.git
git branch -M main && git push -u origin main
```
