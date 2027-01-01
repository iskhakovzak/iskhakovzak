<p><a href="https://atlasmarket.uz"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/name-atlas-dark.svg"><img src="../assets/name-atlas-light.svg" width="242" alt="Atlas Market, atlasmarket.uz"></picture></a></p>

# One bill from 230+ foreign stores, and a shop that holds 200 guests at once

Atlas Market buys in the stores of the US, Europe and China and brings the goods to Tashkent. The buyer pastes a link to a product and gets the whole bill in soums. I designed and built it alone.

<table>
<tr><td>Since</td><td>15 September 2026</td></tr>
<tr><td>Size</td><td>1,283 commits, 220 merged pull requests, 2,558 tests</td></tr>
<tr><td>Built with</td><td>TypeScript, Next.js, React, Tailwind, Drizzle, SQLite, its own server, Claude, MCP</td></tr>
<tr><td>Open it</td><td><a href="https://atlasmarket.uz">atlasmarket.uz</a></td></tr>
</table>

<p>
<a href="https://atlasmarket.uz"><picture>
  <source media="(max-width: 900px)" srcset="../assets/atlas-phone.webp">
  <img src="../assets/atlas.webp" width="100%" alt="Atlas Market: a field for a product link and an itemised bill in soums">
</picture></a>
</p>

## The task

Most foreign stores do not ship to Uzbekistan. And nobody tells the buyer what a jacket costs in the end, with shipping inside the country, a flight paid by weight, customs duty and VAT. Atlas had to name the whole sum before the order, buy the jacket and bring it to Tashkent.

## What was hard

### The sum must not grow after the order

The bill has a line for every part, and the server compares the total with the one that the buyer has seen. When the parcel is weighed, what was too much goes back to the balance. If it costs more, the order stands still until the buyer agrees.

The tests play random histories of orders, payments, refunds and deleted accounts, and the money has to add up in each of them. They have already found four mistakes.

### 200 guests at the same moment

The site runs on one server, and one thread draws its pages. 200 guests at once kept it busy for 7 to 10 seconds. Now a page is drawn once, and the ready bytes go to everyone who would get exactly the same page. A new price is still there on the next request, and the page of a signed-in buyer is never given to anyone else.

<p>
<picture>
  <source media="(max-width: 900px)" srcset="../assets/cases/speed-phone.svg">
  <img src="../assets/cases/speed.svg" width="100%" alt="Before and after. A page while 200 guests come at once: 10 seconds before, 0.1 after. A filter on a slowed phone: 3.6 seconds before, 0.4 after. How far the page jumps while it loads, CLS: 0.63 before, 0 after.">
</picture>
</p>

### A phone that is not new

On a slowed phone the filters of the list of stores answered after 0.8 to 3.6 seconds, and the list jumped while it loaded. Now the server counts everything that the list needs. The filters answer in 0.1 to 0.4 seconds, nothing jumps, and the public pages load 20 to 26 files of scripts less.

### Honest words

It is easy to write “only 2 left” in a shop. Here a test reads the public texts in every language and fails when it finds invented scarcity, hurry or praise. The AI in support keeps to the same rule: a reply that promises a date, a result or money never goes out without a person.

### Security

In December I checked the whole site for holes and closed all 30 findings. Every fix was checked a second time.

## What came out

<table>
<tr><td>Stores</td><td>230+ in the US, Europe and China</td></tr>
<tr><td>A page for 200 guests at once</td><td>0.1 seconds instead of up to 10</td></tr>
<tr><td>PageSpeed on a phone, 1 January 2027</td><td>performance 98, accessibility 100, best practices 96, SEO 100</td></tr>
<tr><td>For other AI assistants</td><td>an open MCP server at <code>atlasmarket.uz/api/mcp</code> totals up an order draft</td></tr>
</table>

## Next

Do you need a shop that counts honestly and stays fast? Write to me [on Telegram](https://t.me/ws_zr) or at [zakir@atlasmarket.uz](mailto:zakir@atlasmarket.uz).

The other cases: [WS Office](ws-office.md) and [BAESILVY FIT](baesilvy-fit.md). Back to [my profile](https://github.com/iskhakovzak).
