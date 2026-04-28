# Natyarasa Cloudflare Email Routing Worker

This Worker handles incoming email for:

- `info@natyarasa.co.uk`

and sends a notification email through the Cloudflare Email Service binding to:

- `enquiries.natyarasa@outlook.com`

No Cloudflare tokens, account IDs, or mailbox credentials are stored in this repository.

## Deploy

1. Install Wrangler locally if needed:

```bash
npm install --save-dev wrangler
```

2. Authenticate Wrangler:

```bash
npx wrangler login
```

3. Deploy the Worker:

```bash
npx wrangler deploy --config cloudflare/email-routing/wrangler.jsonc
```

4. In Cloudflare dashboard, open:

```text
Email > Email Routing > Routes
```

5. Create or update the custom address route:

```text
info@natyarasa.co.uk -> Send to Worker -> natyarasa-email-routing
```

6. Make sure `enquiries.natyarasa@outlook.com` is added and verified as a destination address in Cloudflare Email Routing.

## Verify

Send test emails to:

```text
info@natyarasa.co.uk
```

It should arrive at:

```text
enquiries.natyarasa@outlook.com
```

If a route is accidentally connected to this Worker for another address, the Worker rejects the message instead of forwarding it.
