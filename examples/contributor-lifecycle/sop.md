# Follow a public documentation link

## Preconditions

- Use the dedicated RPA Chrome profile.
- No account, login, private URL, or customer data is required.

## Steps

1. Open `https://example.com`.
2. Find the page's documentation link using its stable `href`.
3. Follow the link once.
4. Stop. Do not submit forms, download files, or modify remote data.

## Success criteria

- The browser visibly leaves `example.com` and opens the linked IANA documentation page.
- The run has no external write action.

## Failure behavior

- If the selector no longer exists, stop and return a repair task.
- Do not replace the selector with a guessed screen coordinate.
