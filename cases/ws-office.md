<p><a href="https://app.atlasmarket.uz"><picture><source media="(prefers-color-scheme: dark)" srcset="../assets/name-ws-office-dark.svg"><img src="../assets/name-ws-office-light.svg" width="237" alt="WS Office, app.atlasmarket.uz"></picture></a></p>

# AI employees that answer in 23 seconds, with every price checked first

WS Office is the office of a small business: chats, sales, booking and social networks on one database, and AI employees who work in all of it. I designed and built it alone.

<table>
<tr><td>In use</td><td>since December 2026, every day in my own office</td></tr>
<tr><td>Size</td><td>33 modules on one database, 5,751 tests</td></tr>
<tr><td>Built with</td><td>TypeScript, Node.js, Hono, PostgreSQL, Drizzle, Claude, MCP</td></tr>
<tr><td>Open it</td><td><a href="https://app.atlasmarket.uz">app.atlasmarket.uz</a></td></tr>
</table>

<p>
<a href="https://app.atlasmarket.uz"><picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="../assets/ws-office-phone-dark.webp">
  <source media="(max-width: 900px)" srcset="../assets/ws-office-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/ws-office-dark.webp">
  <img src="../assets/ws-office-light.webp" width="100%" alt="WS Office with demo data: an AI employee named Nova sells headphones in Uzbek in a chat, and the lead board on a phone.">
</picture></a>
</p>

The screens show demo data, not real clients.

## The task

Clients write to a small business in Telegram, Instagram and WhatsApp and call on the phone, at any hour. The owner needs somebody who answers at once, sells, books and keeps the CRM in order, and whom they can trust with real clients. The hard part was the trust.

<p>
<picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="../assets/agent-phone-dark.svg">
  <source media="(max-width: 900px)" srcset="../assets/agent-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/agent-dark.svg">
  <img src="../assets/agent-light.svg" width="100%" alt="A message from Telegram, WhatsApp, Instagram or a phone call reaches the AI employee. It reads the conversation, searches company knowledge and works through its tools: free slots, booking, lead in CRM, payment link. Then it answers, asks for approval or hands over to a person.">
</picture>
</p>

## What was hard

### It must not invent a price

A language model is just as sure of itself when it is wrong. So code, and not one more prompt, looks at every answer before it leaves. It takes each price, phone, card number and link and looks for it in what the AI has really seen: its instructions, the knowledge of the company, the results of its tools and this chat. Sums that follow from known prices count as known.

<p>
<picture>
  <source media="(max-width: 900px)" srcset="../assets/cases/facts-phone.svg">
  <img src="../assets/cases/facts.svg" width="100%" alt="An example on a split-flap board. Headphones for $39 were found in the price list, two for $78 were counted, delivery for $3 came from a tool, the address of a page is in the knowledge: all of it goes out. A case for $15 was found nowhere, so it is written again as $12, the price from the list.">
</picture>
</p>

What is found nowhere goes back to the AI with an exact remark, and it writes the answer once more. If a figure is still unknown after that, the team sees it marked, or the answer waits for a person. The owner chooses which.

### It must not spend or publish on its own

Posts, mass messages, replies to reviews and spending go into one queue. They wait there until a person says yes.

### The owner wants proof before switching it on

For a week the AI can work in the shadow: it drafts a reply to every message and sends nothing. Then the owner sees how many messages it would have answered, how fast, and its drafts next to what the team wrote.

When its instructions change, it takes an exam. Up to 15 questions of real clients are asked again, and the program compares what the client would learn, such as prices, phones and times, not the wording.

### Things break in the middle of a conversation

- Several messages in a row get one answer, after the last of them.
- When the AI provider is down, the office keeps trying for about 45 minutes. Then the client gets a short message and a person takes over.
- If somebody from the team has answered meanwhile, the AI drops its own reply.
- A second try does not make the same booking twice.

## What came out

My own office from 3 December 2026 to 1 January 2027:

<table>
<tr><td>Answers</td><td>742 in 471 chats</td></tr>
<tr><td>Time to an answer</td><td>half of them within 23 seconds, 73% within a minute</td></tr>
<tr><td>Handed over to a person</td><td>436 times: the client asked for one, complained, or the AI could not help</td></tr>
<tr><td>Cost of the AI</td><td>$67.22 in total, $0.14 per chat</td></tr>
</table>

## Next

Do you need an AI that works with real clients? Write to me [on Telegram](https://t.me/ws_zr) or at [zakir@atlasmarket.uz](mailto:zakir@atlasmarket.uz).

The other cases: [Atlas Market](atlas.md) and [BAESILVY FIT](baesilvy-fit.md). Back to [my profile](https://github.com/iskhakovzak).
