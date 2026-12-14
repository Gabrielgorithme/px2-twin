# HW-BUY3: the German dowel order against AliExpress (HW-SIMPLIFY T4, idea I4)

Why it's queued without waiting for a pick: Gabriel's source order is Amazon.fr → AliExpress → French site → European
site (DESIGN_LOCK, hobby hardware), and order C (Schraubenluchs.de, 77.25 € with assumed 20 € shipping) is a European
site. AliExpress has to be checked properly first. HW-SIMPLIFY made one search and read no prices.

- For every order-C line (and the Amazon.fr dowels if cheaper there), find AliExpress listings that state hardened
  (58-62 HRC or the steel and treatment) and m6 (or ISO 8734 / GB/T 119.2), ideally in the exact lengths so the cuts
  disappear. Record link, pack size, price, shipping to France and the date seen.
- Load-bearing latch pivots (the Ø3 near the nut bore, 3.02 ±0.01) stay m6 with a stated tolerance. Reject listings that
  don't state hardness or tolerance for load-bearing pins.
- Keep the switch only if the basket beats order C clearly (shipping included, delivery time noted). Otherwise say why
  order C stays. A mixed answer (some lines move) is fine if it removes cuts or money.
- Update docs/procurement (list, CSVs) and regenerate the Excel with make_xlsx.py.
Browser rules as HW-BUY: read-only, no sign-in, no cart, no CAPTCHA, no account. Prices are measured only when read on
the page. Hand in docs/handoffs/HW-BUY3.md, plain summary first (old vs new totals), then ## Decisions.
