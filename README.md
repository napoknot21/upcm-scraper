# Alumni Annuaire Scraper

A small, authenticated scraper to query the M2 PF alumni directory and export results to CSV.

It logs in with credentials stored in a `.env` file, submits a search form, parses the result cards, and saves the structured data (name, promotion, email, fonction, entreprise, adresse, formation).

> ⚠️ **Notice**  
> Use this script responsibly and only with permission. Respect the website’s Terms of Service and robots.txt. Avoid aggressive scraping; add delays if needed. Credentials must be yours and handled securely.


## Table of contents

- [Features](#features)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Project structure](#project-structure)
- [.env configuration](#env-configuration)
- [CLI usage](#cli-usage)
- [CSV schema](#csv-schema)
- [Examples](#examples)
- [Notes on ethics & legality](#notes-on-ethics--legality)




## Features

- Authenticates once and reuses a session for subsequent requests.
- Search by first name, last name, promotion (year), company, and city.
- Parses result *cards* into a clean tabular format.
- De-duplicates rows across repeated queries.
- Exports to CSV with stable headers.




## Quick start

### Clone the repo (or copy the single file)

```bash
# Using git (recommended)
git clone https://github.com/napoknot21/upmc-scaper.git
```

Enter to the directory
```
cd upmc-scaper
```

If you only have the single Python script, drop it in a new folder
and place the `README.md` and the `.env` alongside.


### Create a virtual environment and install deps

```bash
python -m venv .venv
```
> Python 3.10+ is recommended

Then activate the environment

```
# Windows
.\.venv\Scripts\activate
```

```
# macOS / Linux
source .venv/bin/activate
```

Finally, Install the dependicies from `requirements.txt` 
```
pip install -r requirements.txt
```
> **`requirements.txt`** (example):
>
> ```
> beautifulsoup4
> python-dotenv
> requests
> ```

If you don’t have a `requirements.txt`, simply run:
```bash
pip install beautifulsoup4 python-dotenv requests
```

### Configure your `.env`

Create a file named `.env` in the project root:

```dotenv
USERNAME_LOGIN=your_username
PASSWORD_LOGIN=your_password
LINK_ANNUAIRE_PHP=https://finance.math.upmc.fr/annuaires/consultation/
```

> Ensure the URL you use is the correct login/search endpoint. Keep credentials private.

### Run

```bash
python script.py --name Alice --last-name Dupont --promotion 2019 --out results.csv
```

You should see something like:

```
OK: 42 unique rows -> results_{date}.csv
```

For more option details (filters), check the `CLI` section bellow



## Requirements

- Python **3.10+** (tested with 3.10/3.11/3.12)
- Packages: `requests`, `beautifulsoup4`, `python-dotenv`
- Network access to the target site
- Valid credentials (owned by you) to authenticate

Optional:
- `curl`/`make`/Docker if you prefer alternative workflows (see FAQ).




## Project structure

For a minimal setup, you might have:

```
.
├── script.py          # the script
├── .env               # credentials and target URL
├── README.md          # this file
└── requirements.txt
```



## `.env` configuration

- `USERNAME_LOGIN` — your login for the annuaire website.
- `PASSWORD_LOGIN` — your password for the annuaire website.
- `LINK_ANNUAIRE_PHP` — the login/search endpoint URL (same URL is used for GET login page and POST search).

> Tip: If your `.env` is in another location, load it manually or export variables via your shell.




## CLI usage

Print help:

```bash
python script.py -h
```

```
usage: script.py [-h] [--name NAME] [--last-name LAST_NAME]
                      [--promotion PROMOTION] [--company COMPANY] [--city CITY]
                      [--num-req NUM_REQ] [--out OUT]

Query M2 PF alumni annuaire (authenticated).

options:
  -h, --help            show this help message and exit
  --name NAME           First name (searchprenom) (default: "")
  --last-name LAST_NAME Last name (searchnom) (default: "")
  --promotion PROMOTION Year (searchpromotion) (default: "")
  --company COMPANY     Company (searchentreprise) (default: "")
  --city CITY           City (searchville) (default: "")
  --num-req NUM_REQ     Repeat the same query N times (default: 1)
  --out OUT             CSV output file (default: results.csv)
```

Basic example:

```bash
python script.py --last-name Martin --promotion 2022 --out martin_2022.csv
```

Repeat the same query 5 times (some sites randomly paginate large results):

```bash
python script.py --company "Morgan Stanley" --num-req 5 --out bnp_multi.csv
```

Search with multiple fields:

```bash
python script.py --name "Camille" --city "Paris" --promotion 2018 --out camille_paris.csv
```


## CSV schema

Output headers are fixed in this order:

| Column       | Description                                    |
|--------------|------------------------------------------------|
| `name`       | Full name as parsed from the card header       |
| `promotion`  | Year (string)                                  |
| `email`      | Email address if present                       |
| `fonction`   | Role / job title                               |
| `entreprise` | Company                                        |
| `adresse`    | Address                                        |
| `formation`  | Additional education info if present           |


---

## Examples

Search by last name, limit to a specific year, write to `dupont_2020.csv`:

```bash
python script.py --last-name Dupont --promotion 2020 --out dupont_2020.csv
```

Broad search by company, more chances to hit pagination randomness — repeat 3x and de-dup:

```bash
python script.py --company "Société Générale" --num-req 3 --out sg.csv
```

City filter only:

```bash
python script.py --city "Londres" --out london.csv
```


## Notes on ethics & legality

- Only access resources you are authorized to use.

- Review and comply with the website’s Terms of Service and any institutional policy.

- Avoid collecting sensitive personal data unnecessarily; securely store/delete outputs when no longer needed.

- If asked to stop scraping, stop immediately.
