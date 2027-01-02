# Hosting options

Read on 1 January 2027, mostly through a tool that summarises pages, so check a price or rule at its link before relying on it. For now it runs on the home server, temporarily open to everyone through Tailscale Funnel. Nothing is chosen for a lasting public site. Costs leave out a domain name and AI use.

The site is plain files (about 15 MB), so any of these can serve it. Saved builds, share links, price comparison and in-page price alerts already work with no server.

| Option | Cost a month | Who can open it | What it adds | Watch out for |
|---|---|---|---|---|
| Home server, Tailscale Serve | $0 | You and people you share the machine with | Nothing to maintain elsewhere | Viewers need Tailscale |
| Home server, Tailscale Funnel | $0 | Anyone | A public `ts.net` address | Opens the home server to the internet; bandwidth cap not stated |
| Home server, Cloudflare Tunnel | $0 | Anyone | Your own domain | Site is down when home is down |
| Cloudflare Workers | $0, or $5 with email alerts | Anyone | Database, daily timer and photo storage in one place | Free daily limits stop the service when passed |
| AWS S3 and CloudFront | About $0 to a few dollars | Anyone | Everything, in separate parts | Most setup, and no overall spending cap |
| GitHub Pages | $0 | Anyone | Simplest from this repo | Not for sites mainly about sales; no server |
| Netlify | $0 or $9 | Anyone | Simple uploads | A daily update uses more than the free credits |
| Vercel Hobby | $0 | Anyone | Simple uploads | Non-commercial use only |
| Small rented server | About $5 and up | Anyone | Everything, self-run | You patch it and back it up |

**If it stays private:** Tailscale Serve is the quickest.
**If it goes public:** Cloudflare Workers fits the whole feature list best. The home server can still run the daily job and push the files to it.

## The parts that need a decision

### Saving
Works now in each browser, with a backup file to move between devices. Accounts would need a database and a sign-in (Cloudflare D1, or DynamoDB on AWS).

### AI shop search and photo fitting
On claude.ai these use each viewer's own plan. Anywhere else:
- A Claude subscription may not serve other people. Anthropic's rules say developers may not "route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users" ([legal page](https://code.claude.com/docs/en/legal-and-compliance)). It takes an API key behind a server.
- Worked out from [list prices](https://platform.claude.com/docs/en/about-claude/pricing): a shop search costs about $0.05 (Haiku 5.5) to $0.21 (Opus 5.6), mostly the $10 per 1,000 web searches. A photo fit costs about $0.002 to $0.07.
- It would need sign-in, a limit per visitor and a monthly spending limit. Asking visitors for their own key is riskier, because a leaked key opens their account.
- Cheapest choice: leave both off the public site and keep them on the claude.ai page.

### Shop photos
- Cut-outs made from shop photos are copies, so showing them publicly needs the shop's permission. A text link to the shop is the safest thing to show.
- For now the site is for personal use and permission is assumed. Get it in writing before going public, or swap the photos for plain drawings (step 6 in `PLAN.md`).
- This repo is public and already holds shop photos, so the same question applies to it.
- Whether fair use covers any of this is a question for a lawyer.

### Daily prices
- `tools/daily.sh` can run from cron on the home server with no AI at all, which is cheaper and more predictable than a Claude job.
- A scheduled `claude -p` job for personal use appears to be allowed on a paid plan, and counts against its limits ([authentication](https://code.claude.com/docs/en/authentication), [plan use](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)). It is useful for jobs that need judgement, such as sorting new parts, or for updating the claude.ai page.
- [Shopify's API terms](https://www.shopify.com/legal/api-terms) restrict building a product index and copying catalogues without consent. Most shops in `tools/shops.json` use Shopify. namokiMODS' `agents.md` also asks server-side agents to sign their requests (Web Bot Auth), which the script does not do. Permission is assumed while this is personal; set `on` to false to leave a shop out.
- GitHub's own timer can be delayed or skipped, and stops after 60 days without activity in a public repo.

### Earning from links
namokiMODS has an affiliate programme. Affiliate links may count as commercial use on Tailscale Personal, GitHub Pages and Vercel Hobby, so ask first.

## Sources
Tailscale: [pricing](https://tailscale.com/pricing), [Funnel](https://tailscale.com/kb/1223/funnel), [Serve](https://tailscale.com/kb/1312/serve), [sharing](https://tailscale.com/kb/1084/sharing).
Cloudflare: [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), [limits](https://developers.cloudflare.com/workers/platform/limits/), [D1](https://developers.cloudflare.com/d1/platform/pricing/), [R2](https://developers.cloudflare.com/r2/pricing/), [email](https://developers.cloudflare.com/email-service/platform/pricing/), [Tunnel](https://developers.cloudflare.com/tunnel/).
AWS: [CloudFront flat-rate plans](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html) (a $0 plan exists, but not for accounts on the AWS Free Tier), [new accounts](https://aws.amazon.com/free/), [Lambda](https://aws.amazon.com/lambda/pricing/), [budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html).
Others: [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [GitHub schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [Netlify](https://www.netlify.com/pricing/), [Vercel terms](https://vercel.com/legal/terms), [Lightsail](https://aws.amazon.com/lightsail/pricing/), [Hetzner](https://www.hetzner.com/cloud/regular-performance/).
Photos: [US Copyright Office on fair use](https://www.copyright.gov/help/faq/faq-fairuse.html).
