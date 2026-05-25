# LinkedIn authentication (optional)

If anonymous scraping fails in your environment, use an authenticated session.

1. Log in to LinkedIn in Chrome.
2. Open DevTools → **Application** → **Cookies** → `https://www.linkedin.com`.
3. Copy the value of the `li_at` cookie.
4. Set in `.env`:

   ```
   LI_AT_COOKIE=<paste value here>
   ```

See the [scraper README](https://github.com/spinlud/py-linkedin-jobs-scraper#anonymous-vs-authenticated-session) for details.

Recommended rate limits when authenticated: `SCRAPER_SLOW_MO=0.5`, `SCRAPER_MAX_WORKERS=1`.
