# Vintage Label Works - website

A plain HTML site (no build step, no server, no monthly fees). Open `index.html` in a browser to see it.

| Page | What it does |
|---|---|
| `index.html` | Short intro, one tile per category, how the labels are made |
| `about.html` | Why and how the labels are made (from the first GarageJournal post) |
| `category.html?c=<id>` | Grid of before/after pairs for one category; click one for the big view and story |
| `contact.html` | Contact form with photos and drawings, emailed to you by our own function (below) |
| `thanks.html` | Shown after a message is sent |

## Editing
- **Name, email, Instagram link:** `assets/js/config.js`
- **Categories and jobs:** `assets/js/data.js`. `CATEGORIES` holds the home page tiles (name, description, cover photo). `GALLERY` has one line per job (category, title, after photo, before photo, story). Photos are in `images/work/`. Jobs `gj001`-`gj017` came from the GarageJournal thread (pages 1-10), added by hand.
- **Look:** `assets/css/style.css`
- **Search:** the box on the home page finds jobs by the words in their title, story and category name (every word typed must be there); `index.html?q=delta` searches straight away, which is what the small box in the header of the other pages does. Nothing to update: it reads `data.js`.

## Contact form (our own, no FormSubmit)
The form posts to the Supabase edge function `vlw-contact` (source in `server/vlw-contact/index.ts`), in the same Supabase project as Sign Design and Cut. It emails each message through Resend, with the visitor's photos and drawings attached (up to 8 files, 15 MB) and Reply-To set to the visitor, so pressing Reply answers them.
- **Where messages go:** `mattscher@hotmail.com`, or the `VLW_TO` secret on the function if set.
- **Sent from:** the `MAIL_FROM` address already used by Sign Design and Cut, under the name "Vintage Label Works". To send from a vintagelabelworks.com address, verify that domain in Resend and set the `VLW_MAIL_FROM` secret, e.g. `Vintage Label Works <contact@vintagelabelworks.com>`.
- **Redeploy after changing it:** `supabase functions deploy vlw-contact --no-verify-jwt`
- The form's URL is `contactUrl` in `config.js`. Spam robots are caught by a hidden field (`_honey`).

## Going live on vintagelabelworks.com (Cloudflare Pages, free)
1. Cloudflare dashboard > **Workers & Pages** > **Create** > **Pages** > **Connect to Git** and pick the GitHub repository with this site.
2. Settings: Framework preset **None**. Build command **empty**. Build output directory: the folder holding `index.html` (`/`, the top of this repository).
3. **Save and Deploy.** The site goes live at `<project>.pages.dev`.
4. Project > **Custom domains** > add `vintagelabelworks.com` and `www.vintagelabelworks.com`. Cloudflare sets up DNS and HTTPS by itself, since the domain is in the same account.
5. From now on, every change pushed to the production branch updates the live site within a minute. Other branches get their own preview addresses, which serve as a staging site.

## mattblast.com forwarding to vintagelabelworks.com
1. In the **mattblast.com** zone > **DNS**: add an `A` record, name `@`, IPv4 `192.0.2.1`, Proxy **on** (orange cloud). Add the same with name `www`. This placeholder address is never contacted; Cloudflare answers first.
2. **Rules** > **Redirect Rules** > **Create rule**: "All incoming requests", then "Dynamic" redirect to `concat("https://vintagelabelworks.com", http.request.uri.path)`, status **301**, preserve query string.

**After changing a file in `assets/`:** raise the `?v=` number on its links in every page (index, about, category, contact, thanks), so browsers fetch the new copy at once.
