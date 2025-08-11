#!/usr/bin/env python3
# ip_tracker_v2_plus.py
# TTC IP Tracker — Version 2 (Enhanced with Animation & Big Banner)

import requests, sys, csv, json, socket, subprocess, shutil, os, time
from datetime import datetime
from urllib.parse import quote_plus

# Optional modules
try:
    import whois
except:
    whois = None

try:
    from colorama import init as colorama_init, Fore, Style
    colorama_init(autoreset=True)
except:
    class FG:
        RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = RESET = ''
    Fore = FG()
    Style = type("S", (), {"BRIGHT": "", "NORMAL": ""})

API_URL = "http://ip-api.com/json/"
APP_NAME = "TTC IP TRACKER"
VERSION = "v2.0"
DEV = "Developer: Mahim | Termux TX CMD"
CSV_FILE = "ip_lookup_history_v2.csv"
JSON_FILE = "ip_lookup_history_v2.json"

BANNER_BIG = r"""
████████╗██████╗  ██████╗        ████████╗████████╗███████╗
╚══██╔══╝██╔══██╗██╔═══██╗       ╚══██╔══╝╚══██╔══╝█════╝
   ██║   ██████╔╝██║   ██║          ██║      ██║   ██ 
   ██║   ██╔═══╝ ██║   ██║          ██║      ██║   ██╔══╝  
   ██║   ██║     ╚██████╔╝          ██║      ██║   ███████╗
   ╚═╝   ╚═╝      ╚═════╝           ╚═╝      ╚═╝   ╚══════╝
        T T C    I P   T R A C K E R   —   VERSION 2
"""

def animated_intro():
    os.system("clear")
    print(Fore.CYAN + Style.BRIGHT)
    text = "Loading TTC IP Tracker v2..."
    for c in text:
        print(c, end='', flush=True)
        time.sleep(0.05)
    time.sleep(0.5)
    dots = "⏳ Please wait while we prepare..."
    print("\n" + Fore.YELLOW)
    for c in dots:
        print(c, end='', flush=True)
        time.sleep(0.03)
    time.sleep(0.5)
    os.system("clear")

def print_banner():
    print(Fore.MAGENTA + Style.BRIGHT + BANNER_BIG)
    print(Fore.YELLOW + f" {APP_NAME} — {VERSION}")
    print(Fore.CYAN + f" {DEV}")
    print(Fore.GREEN + " Use responsibly. Only query IPs you own or have permission to query.\n" + Fore.RESET)

def get_public_ip():
    try:
        return requests.get("https://api.ipify.org?format=json", timeout=8).json().get("ip")
    except:
        return None

def query_ip(ip):
    try:
        return requests.get(API_URL + ip, timeout=8).json()
    except Exception as e:
        return {"status":"fail", "message": str(e)}

def reverse_dns(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except:
        return None

def do_whois(query):
    if not whois:
        return None
    try:
        w = whois.whois(query)
        return {
            "domain_name": w.domain_name,
            "registrar": getattr(w, "registrar", None),
            "creation_date": getattr(w, "creation_date", None),
            "expiration_date": getattr(w, "expiration_date", None),
            "emails": getattr(w, "emails", None)
        }
    except:
        return None

def build_map_links(lat, lon):
    if not lat or not lon:
        return {}
    return {
        "Google Maps": f"https://www.google.com/maps/search/?api=1&query={quote_plus(f'{lat},{lon}')}",
        "OpenStreetMap": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=12/{lat}/{lon}"
    }

def pretty_print(data, extras):
    if data.get("status") != "success":
        print(Fore.RED + f"Lookup failed: {data.get('message', 'Unknown error')}")
        return

    print(Fore.CYAN + "="*60)
    print(Fore.GREEN + Style.BRIGHT + f"RESULTS for {data.get('query')} ({data.get('country')} - {data.get('countryCode')})")
    print(Fore.CYAN + "="*60)
    for k, v in [
        ("City", data.get("city")),
        ("Region", f"{data.get('regionName')} ({data.get('region')})"),
        ("ZIP", data.get("zip")),
        ("Lat, Lon", f"{data.get('lat')}, {data.get('lon')}"),
        ("Timezone", data.get("timezone")),
        ("ISP", data.get("isp")),
        ("Org", data.get("org")),
        ("AS", data.get("as")),
        ("Reverse DNS", extras.get("reverse_dns")),
        ("WHOIS", extras.get("whois")),
    ]:
        print(Fore.YELLOW + f"{k:15} " + Fore.RESET + str(v))

    print(Fore.CYAN + "-"*60)
    links = build_map_links(data.get("lat"), data.get("lon"))
    for name, link in links.items():
        print(Fore.MAGENTA + f"{name:15} " + Fore.RESET + link)
    print(Fore.CYAN + "="*60)

def main_menu():
    animated_intro()
    print_banner()
    while True:
        print(Fore.BLUE + "Options:")
        print("  1) Lookup an IP or domain")
        print("  2) Lookup my public IP")
        print("  3) Exit")
        choice = input(Fore.YELLOW + "Choose (1/2/3): ").strip()
        if choice == "1":
            target = input("Enter IP or domain: ").strip()
            run_lookup(target)
        elif choice == "2":
            myip = get_public_ip()
            if not myip:
                print(Fore.RED + "Could not detect public IP.")
                continue
            run_lookup(myip)
        elif choice == "3":
            print(Fore.CYAN + "Goodbye — use responsibly.")
            sys.exit()
        else:
            print("Invalid choice.")

def run_lookup(target):
    if not target:
        print(Fore.RED + "No target entered.")
        return
    try:
        ip = socket.gethostbyname(target)
    except:
        ip = target
    data = query_ip(ip)
    extras = {
        "reverse_dns": reverse_dns(ip),
        "whois": do_whois(target)
    }
    pretty_print(data, extras)

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit()
