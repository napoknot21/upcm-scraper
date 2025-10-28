from __future__ import annotations

import os
import sys
import re
import csv
import requests
import argparse
import datetime as dt

from typing import Dict, List

from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

USERNAME_LOGIN = os.getenv("USERNAME_LOGIN")
PASSWORD_LOGIN = os.getenv("PASSWORD_LOGIN")
LINK_ANNUAIRE_PHP = os.getenv("LINK_ANNUAIRE_PHP")

HEADERS = {

    "User-Agent" : "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "text/html",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
    "Upgrade-Insecure-Requests": "1",

}


def authentication (session : requests.Session, url = LINK_ANNUAIRE_PHP, username = USERNAME_LOGIN, password = PASSWORD_LOGIN, headers = HEADERS) :
    """
    
    """

    r1 = session.get(url, headers=headers, timeout=30)
    r1.raise_for_status()

    # POST credentials
    payload = {

        "loginuser" : username,
        "passworduser" : password

    }

    r2 = session.post(url, data=payload, headers=headers, timeout=20, allow_redirects=True)
    r2.raise_for_status()

    if "authentification" in r2.text.lower():
        raise RuntimeError("\n[-] Authentication rejected (bad/expired credentials).") 


def search (session : requests.Session, url = LINK_ANNUAIRE_PHP, headers = HEADERS, data : Dict = None) -> str:
    """
    Submit the search form; returns HTML text.
    """
    data = payload_search() if data is None else data

    r = session.post(url, data=data, headers=headers, timeout=20)
    r.raise_for_status()

    return r.text


def payload_search (name = "", last_name = "", promotion = "", company = "", city = "") :
    """
    
    """
    payload = {

        "searchnom" : name,
        "searchprenom" : last_name,
        "searchpromotion" : promotion,
        "searchentreprise" : company,
        "searchville" : city,

    }

    return payload


def parse_cards (html : str) -> list[Dict] :
    """
    Parse M2 annuaire search results HTML and return a list of dicts:
    {name, promotion, email, fonction, entreprise, adresse, formation}
    """
    soup = BeautifulSoup(html, "html.parser")

    results: list[dict] = []

    for card in soup.select("div.card") :

        header = card.select_one(".card-header")
        body = card.select_one(".card-body")
        
        if not header or not body :
            continue

        # Promotion is in a right-floated div
        promo_div = header.select_one(".float-right")
        promotion = ""

        if promo_div :

            m = re.search(r"Promotion:\s*(\d{4})", promo_div.get_text(" ", strip=True))

            if m :
                promotion = m.group(1)

        # Name is the header text without the promo div's text
        # Approach: take header text, subtract promo's text if present
        header_text = header.get_text(" ", strip=True)
        promo_text = promo_div.get_text(" ", strip=True) if promo_div else ""
        name_raw = header_text.replace(promo_text, "")
        name = _clean(name_raw)

        # Body has repeated pattern: <em>Label: </em>value<br/>
        fields = {

            "email": "",
            "fonction": "",
            "entreprise": "",
            "adresse": "",
            "formation": "",
        
        }

        for em in body.find_all("em") :

            label = _clean(em.get_text(" ", strip=True)).rstrip(":").lower()
            
            # value is the immediate text after </em> before <br/>
            val = ""
            
            # Collect contiguous text nodes until a <br> or next <em>
            node = em.next_sibling
            chunks = []
            
            while node and getattr(node, "name", None) != "em" :

                if getattr(node, "name", None) == "br" :
                    break
                
                if isinstance(node, str) :
                    chunks.append(node)

                node = node.next_sibling
            
            val = _clean("".join(chunks))

            if "email" in label :
                fields["email"] = val
            
            elif "fonction" in label :
                fields["fonction"] = val

            elif "entreprise" in label :
                fields["entreprise"] = val

            elif "adresse" in label :
                fields["adresse"] = val

            elif "formation" in label :
                fields["formation"] = val

        results.append(
            {
                "name": name,
                "promotion": promotion,
                **fields
            }
        )

    return results


def save_to_csv (rows : list[Dict], path : str) -> None :
    """
    
    """
    if not rows :

        # Create an empty CSV with headers
        headers = ["name", "promotion", "email", "fonction", "entreprise", "adresse", "formation"]
        
        with open(path, "w", newline="", encoding="utf-8") as f :
            csv.DictWriter(f, fieldnames=headers).writeheader()
        return
    
    headers = ["name","promotion","email","fonction","entreprise","adresse","formation"]
    
    with open(path, "w", newline="", encoding="utf-8") as f :

        w = csv.DictWriter(f, fieldnames=headers)
        
        w.writeheader()
        w.writerows(rows)


def _clean (s : str | None) :
    """
    
    """
    if not s :
        return ""
    
    # normalize spaces and trim
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


# ---------- CLI ----------


def build_argparser () -> argparse.ArgumentParser :
    """
    
    """
    now = dt.datetime.now().strftime("%Y-%m-%dT%H-%M")
    filename = "results_" + now + ".csv"
    
    p = argparse.ArgumentParser(
        description="Query M2 PF alumni annuaire (authenticated).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # search fields
    p.add_argument("--name", default="", help="First name (searchprenom)")
    p.add_argument("--last-name", default="", help="Last name (searchnom)")
    p.add_argument("--promotion", default="", help="Year (searchpromotion)")
    p.add_argument("--company", default="", help="Company (searchentreprise)")
    p.add_argument("--city", default="", help="City (searchville)")

    # execution controls
    p.add_argument("--num-req", type=int, default=1, help="Repeat the same query N times")
    p.add_argument("--out", default=filename, help="CSV output file")

    return p


# ----------- Main ---------


def main (argv : list[str] | None = None) -> int :
    """
    
    """
    args = build_argparser().parse_args(argv)

    all_rows: List[Dict[str, str]] = []

    with requests.Session() as s:
        # auth once
        authentication(s, LINK_ANNUAIRE_PHP, USERNAME_LOGIN, PASSWORD_LOGIN)

        payload = payload_search(
        
            name=args.name,
            last_name=args.last_name,
            promotion=args.promotion,
            company=args.company,
            city=args.city,
        
        )

        # run the same search N times (site may return random subsets when too many results)
        for i in range(args.num_req) :
            
            html = search(
                s,
                LINK_ANNUAIRE_PHP,
                HEADERS,
                payload
                
            )
            
            rows = parse_cards(html)
            all_rows.extend(rows)

    # de-duplicate results by (name, email, promotion) triplet
    seen, deduped = set(), []
    
    for r in all_rows :
        
        key = (r["name"], r["email"], r["promotion"])
        
        if key in seen:
            continue
        
        seen.add(key)
        deduped.append(r)

    save_to_csv(deduped, args.out)
    print(f"OK: {len(deduped)} unique rows -> {args.out}")
    
    return 0


if __name__ == "__main__" :
    """
    
    """
    raise SystemExit(main())
