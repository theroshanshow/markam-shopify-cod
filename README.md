# Markam Shopify COD

A local cash-on-delivery review queue for Indian Shopify merchants. Turn an order export into individual English or Hinglish WhatsApp drafts and keep track of replies.

**[Download ZIP](https://github.com/theroshanshow/markam-shopify-cod/archive/refs/heads/main.zip)** · Extract the ZIP, open **index.html** in Chrome and choose **Try sample orders**. The sample disables WhatsApp. No installation, Shopify credentials or API keys are needed.

## Try a two-minute dispatch test

Use **Try sample orders** on your phone or laptop. Choose Hinglish, open a draft, mark one sample Confirmed and export progress. Refresh, import that file and check whether the same order is still Confirmed.

[Share your test result](https://github.com/theroshanshow/markam-shopify-cod/issues/3) with your device type and one step you would change. No real orders, screenshots or customer information please.

**Want to contribute?** Start with the [Hindi draft](https://github.com/theroshanshow/markam-shopify-cod/issues/1) or [skipped-order summary](https://github.com/theroshanshow/markam-shopify-cod/issues/2). The [contribution guide](CONTRIBUTING.md) explains local setup and tests.

## Daily workflow

1. Export orders from one store as a UTF-8 CSV. Choose **Import orders CSV**. Check the queue against Shopify before contacting anyone.
2. Choose a language and select **Review draft**. Check the order, amount, recipient and consent. Edit the message if needed.
3. **Open WhatsApp** passes the number and message to WhatsApp in a link. Review and send there. Mark **Contacted** manually after sending.
4. Record replies as **Confirmed** or **Cancel requested**. Verify cancellation requests in Shopify before changing the actual order.
5. **Export progress** before closing or refreshing. Import that CSV to continue. It replaces the queue and does not merge new orders. Check for changes in Shopify before resuming.

This is an independent offline utility. It does not sync with Shopify, receive replies, send automatically, verify identity, cancel orders or detect fraud. WhatsApp requires internet access.

## Expected CSV

Required headers are Name, Payment Method, Total, Currency, Financial Status, Fulfillment Status and Cancelled at. Optional headers are Shipping Name, Shipping Phone and Phone. Header matching ignores case.

Only pending, unfulfilled INR orders with blank cancellation dates and payment method COD, Cash on Delivery or Cash on Delivery (COD) are included. The first matching row per order name wins. Custom gateways and mixed payments are skipped. Use a standard Shopify export with a decimal point and no thousands separators. File limit is 10 MB.

The import notice shows counts only. Each nonblank row gets the first reason that applies, in this order.

1. Missing order name
2. Duplicate of an already accepted order
3. Missing or non-COD payment method
4. Cancelled
5. Fulfillment status other than unfulfilled
6. Payment status other than pending
7. Invalid total
8. Missing or non-INR currency

A skipped row leaves its order name available for a later eligible row. Imports keep the current search and status filter. An invalid file or a file with no matching orders leaves the queue intact.

The draft uses the exported total. Check any discounts, edits and balance due separately. Only Indian mobile numbers with 10 digits or country code 91 are supported. Invalid numbers disable WhatsApp.

## Privacy

The page has no analytics, server or external dependencies. Progress exports contain customer details in plain text. Keep them private, delete them when no longer needed and never commit them. WhatsApp links can appear in browser history. Use only synthetic data in issues and tests.

## Development

The app is a single HTML file. Run the data tests with Node.js 20 or newer from the project folder.

    node test.mjs

Optional browser smoke test with Python and Playwright (WhatsApp is mocked).

    python -m pip install playwright
    python -m playwright install chromium
    python test.py

Contributions welcome. Open an issue with synthetic input, expected results and actual results. For pull requests, add a regression test and check narrow screens. Ideas include custom payment method mapping and additional Indian languages.

Released under the MIT License.
