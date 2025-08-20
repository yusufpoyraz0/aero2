````markdown name=dns-and-deploy.md
```markdown
# DNS, SSL and Deployment steps for aero.net.tr

This document lists the exact DNS records to add in your domain registrar (IHS), how to obtain an IP address, and the server-side steps to deploy the project.

## DNS records to add (copy/paste into IHS panel)
Replace <SERVER_PUBLIC_IP> with the public IPv4 address of the server where you'll deploy the app.

1) Apex domain (aero.net.tr) - A record
- Type: A
- Host/Name: @
- Value/Points to: <SERVER_PUBLIC_IP>
- TTL: Automatic

2) WWW subdomain - CNAME record
- Type: CNAME
- Host/Name: www
- Value/Points to: aero.net.tr
- TTL: Automatic

Optional: If you put API on a separate subdomain (api.aero.net.tr) add:
- Type: A
- Host: api
- Value: <SERVER_PUBLIC_IP>

## If you use a CDN/managed platform (Vercel/Netlify)
- Add www.aero.net.tr to Vercel domains and follow their DNS instructions (they'll provide a CNAME or A records).

## Example placeholder you can paste now (replace with real IP):
- A @ -> 203.0.113.25
- CNAME www -> aero.net.tr

> Note: 203.0.113.0/24 is TEST/EXAMPLE range. Replace with your real server IP.

## Server setup summary (Ubuntu)
1. Create project folder: `/var/www/aero`
2. Clone repo and install dependencies for frontend and backend
3. Create `/var/www/aero/.env.production` from `infra/.env.production.example` and fill values
4. Install ffmpeg: `sudo apt update && sudo apt install -y ffmpeg`
5. Setup PostgreSQL and run `npx prisma migrate deploy` and `npx prisma generate`
6. Start uvicorn backend: use `systemd` service file `infra/systemd/aero-backend.service`
7. Build and run frontend (Next.js) using `npm run build` and `npm start` under `infra/systemd/nextapp.service` (or use PM2)
8. Install Nginx and drop `infra/nginx/aero.net.tr.conf` into `/etc/nginx/sites-available/` and symlink to `sites-enabled`
9. Obtain TLS certs with certbot:
   - `sudo apt install certbot python3-certbot-nginx`
   - `sudo certbot --nginx -d aero.net.tr -d www.aero.net.tr`

## Env variables you must fill in registrar/hosting dashboard (if using Vercel)
- NEXTAUTH_URL=https://www.aero.net.tr
- NEXTAUTH_SECRET=longrandomstring
- DATABASE_URL, AWS_*, OPENAI_API_KEY, etc.

## Troubleshooting
- If uploads fail: check `client_max_body_size` in Nginx and `api.bodyParser.sizeLimit` in next.config.js
- ffmpeg errors: ensure `FFMPEG_PATH` points to the ffmpeg binary and binary is executable
- CORS: allow origins matching your frontend domains in backend or use proxy
``