# Bug reports from support (sprint 48)

1. Customers using WELCOME10 get about 19% off instead of 10%.
2. Totals are sometimes 1 cent off. Rule from finance: every amount (subtotal, discount, VAT, total) is in whole cents, rounded to the nearest cent with halves rounded **up**. Subtotal is before discount; VAT (22%) is computed on the discounted amount; total = subtotal − discount + VAT.
3. A mistyped discount code is silently ignored. It must raise `ValueError`.
4. Orders can push stock below zero. If any line cannot be fulfilled, `place_order` must raise `OutOfStock` and leave **all** stock unchanged. The same SKU can appear in several lines of one order.
5. Quantities of 0 or negative are accepted. They must raise `ValueError`. Unknown SKUs must raise `ValueError` too (today: KeyError).
