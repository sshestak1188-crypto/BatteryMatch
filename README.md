# BatteryMatch

Search a local battery fitment CSV from Telegram or the command line.
Python 3.10+ and the standard library only. The chat interface is in Russian.

## Quick start

Extract the archive and open PowerShell in the folder containing bot.py.

    py -3 bot.py Demo City 2017 2,0
    py -3 -m unittest -v

On Linux or macOS replace 'py -3' with 'python3'.
The demo query returns SAMPLE-60 and SAMPLE-62, cheapest first.
All bundled data is fictional. Do not use it to select a real battery.

## Run a Telegram bot

Create a dedicated bot with @BotFather. In Windows PowerShell run

    $env:BOT_TOKEN = (Get-Credential -UserName bot -Message "Paste token in password field").GetNetworkCredential().Password
    py -3 bot.py

Send /start in a private chat, then try the example above. Stop with Ctrl+C.
Clear the token with Remove-Item Env:BOT_TOKEN. Never commit credentials.
Only run one polling process per token. This example does not use webhooks.
Telegram processes chat messages. The bot does not persist them locally.
Anyone who can message the bot can query its catalog. Use public data only.

## Catalog

Use demo.csv as the header template for a UTF-8 comma-separated CSV.
Set CATALOG to the path of your own file before starting, e.g.

    $env:CATALOG = "C:\Catalog\public.csv"

Each row explicitly pairs a vehicle with one SKU. Start and end are inclusive
years. Engine is a single token (2.0 and 2,0 match, 2 and 2.0 differ).
Quote CSV fields containing commas. Use positive integers for capacity (Ah),
cold cranking current (A), dimensions (mm) and price (whole rubles).
Results are capped at ten. No fuzzy matching or compatibility inference.
The bot cannot check trim, terminals, polarity or start-stop requirements.
Verify every entry against authoritative fitment data before real use.

## Contributing

Include a synthetic CSV row, query and expected result in a bug report.
Run the test suite before submitting changes. Do not attach customer data,
private catalogs or credentials.

## License

[MIT](LICENSE)
