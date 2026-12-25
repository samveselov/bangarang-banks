# bangarang-banks

Exchange rates of Armenian banks in one small file, collected twice a day from the banks' own public pages: cash and non-cash, buy and sell.

This is the data of an optional add-on for the currency converter [bangarang exchange](https://github.com/samveselov/bangarang-exchange). To see the rates in the app, tap the gear, then Bank rates, and turn on "Banks of Armenia". You need version 2.8.6 or newer. The converter works without it.

## Files

The files are in the [`data`](https://github.com/samveselov/bangarang-banks/tree/data) branch.

| File | What is inside |
| --- | --- |
| [`armenia.json`](https://github.com/samveselov/bangarang-banks/blob/data/armenia.json) | the rates from the last reading |
| [`history/`](https://github.com/samveselov/bangarang-banks/tree/data/history) | all saved days: one file a year, one line a day |
| [`year.json`](https://github.com/samveselov/bangarang-banks/blob/data/year.json) | the last year, packed for the app |
| [`addons.json`](https://github.com/samveselov/bangarang-banks/blob/data/addons.json) | the list of add-ons that the app shows |

**`armenia.json`.** `time` is when the pages were read, in UTC. Every bank has the address of its page, its name, a short name and its rates in Armenian drams for 1 unit of the currency:

```json
"rates": {
 "cash": {"USD": [353, 359]},
 "account": {"USD": [354, 358]}
}
```

`cash` is for cash, `account` is non-cash. The first number is BUY: the bank buys the currency from you. The second is SELL: the bank sells it to you. The numbers here are only an example.

**`history/`** has the same rates for each day and bank. A day is a day in Yerevan. The second reading of a day replaces the first, and a bank that did not answer keeps what it already had.

**`year.json`** has roubles, US dollars, euros and Canadian dollars only. `days` is the list of days, and every bank has a row of BUY and a row of SELL numbers for them. `0` means "same as the day before", `null` means "no rate that day".

**`addons.json`** has one entry for each add-on: its `id`, the `currency` of the rates, the names of the files with the `rates` and their `history`, and a `title` and a short text `about` it in four languages. The file is edited in the `main` branch and copied to `data` with every collection. The app reads the list from here, so a new add-on needs a new entry and its files, not a new version of the app.

## Banks

[Acba](https://acba.am/en) (cash only), [AMIO](https://amiobank.am/en), [Araratbank](https://www.araratbank.am/en/), [Armeconombank](https://www.aeb.am/en), [Artsakhbank](https://www.artsakhbank.am/en) (history only, see below), [Byblos](https://www.byblosbankarmenia.am/en), [Converse](https://conversebank.am/en/exchange-rate/), [Evocabank](https://www.evoca.am/en), [Unibank](https://www.unibank.am/en/), [VTB Armenia](https://www.vtb.am/en/currency).

## Where the history comes from

- Artsakhbank does not answer GitHub servers, so it has no rates in `armenia.json`. But it keeps an open archive on its [rates page](https://www.artsakhbank.am/exchange-rates), one page a day. Its days since 25 December 2025 were read from there with `archive.py`. New days are added the same way, by hand and without a schedule, so the latest ones may be missing.
- The other banks have no such archive that we know of, so their history starts on 25 December 2026 and grows by one line a day.

## Good to know

- Rates are for information only. **Check with the bank before you exchange:** a branch may have its own rate, and the rate may have changed since the last reading.
- The collection is planned for 07:17 and 12:17 UTC, which is 11:17 and 16:17 in Yerevan. GitHub may start it hours late, so always look at the time in the file.
- If a bank does not answer or changes its page, it has an `error` in the file instead of rates. Old numbers are never passed off as new ones. The app keeps the last rates it has from that bank and shows their own date.
- If fewer than half of the banks answer, nothing is saved and the previous file stays.
- When there are at least three rates for a currency, one that is more than a third away from their median is dropped as a reading error. So is a pair where SELL is lower than BUY or more than 1.6 times higher.
- This project is not connected with any of the banks. If you represent one and do not want it here, please [open an issue](https://github.com/samveselov/bangarang-banks/issues).

## Run it yourself

Python 3, nothing to install. Read the banks, add the rates to the history in the folder `data`, and add new days from the Artsakhbank archive:

```
python3 armenia.py --json armenia.json
python3 history.py --data data armenia.json
python3 archive.py --data data
```

The code is under the [MIT License](LICENSE). The rates belong to the banks that publish them.
