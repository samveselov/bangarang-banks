# bangarang-banks

Exchange rates of Armenian banks in one small file, collected twice a day from the banks' own public pages: cash and non-cash, buy and sell.

**File:** [`armenia.json`](https://github.com/samveselov/bangarang-banks/blob/data/armenia.json) in the `data` branch. The time inside it is when the pages were read, in UTC.

It is meant as an optional add-on for the currency converter [bangarang exchange](https://github.com/samveselov/bangarang-exchange). The app does not use it yet and works without it.

## Banks

[Acba](https://acba.am/en) (cash only), [AMIO](https://amiobank.am/en), [Araratbank](https://www.araratbank.am/en/), [Armeconombank](https://www.aeb.am/en), [Artsakhbank](https://www.artsakhbank.am/en) (does not answer GitHub servers), [Byblos](https://www.byblosbankarmenia.am/en), [Converse](https://conversebank.am/en/exchange-rate/), [Evocabank](https://www.evoca.am/en), [Unibank](https://www.unibank.am/en/), [VTB Armenia](https://www.vtb.am/en/currency).

## Good to know

- Rates are for information only. **Check with the bank before you exchange:** a branch may have its own rate, and the rate may have changed since the last reading.
- If a bank does not answer or changes its page, it has no rates in the file. Old numbers are never passed off as new ones.
- A number far from what the other banks show is dropped as a reading error.
- GitHub may start the collection hours late, so always look at the time in the file.
- This project is not connected with any of the banks. If you represent one and do not want it here, please [open an issue](https://github.com/samveselov/bangarang-banks/issues).

## Run it yourself

Python 3, nothing to install:

```
python3 armenia.py --json armenia.json
```

The code is under the [MIT License](LICENSE). The rates belong to the banks that publish them.
