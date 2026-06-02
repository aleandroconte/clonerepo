#!/usr/bin/env python3
"""
clone_repos.py
Clona i seguenti repository GitHub:
  - https://github.com/4m3rr0r/CVE-2025-47812-poc.git
  - https://github.com/vdohney/keepass-password-dumper.git
"""

import os
import sys
import subprocess
from pathlib import Path

# ─── CONFIGURAZIONE ────────────────────────────────────────────────────────────

REPOS = [
    {
        "url":  "https://github.com/4m3rr0r/CVE-2025-47812-poc.git",
        "name": "CVE-2025-47812-poc",
    },
    {
        "url":  "https://github.com/vdohney/keepass-password-dumper.git",
        "name": "keepass-password-dumper",
    },
]

# ───────────────────────────────────────────────────────────────────────────────

BOLD   = "\033[1m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
RESET  = "\033[0m"

def banner():
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════╗
║         GitHub Repo Cloner - Kali        ║
║   CVE-2025-47812  ·  KeePass Dumper      ║
╚══════════════════════════════════════════╝{RESET}
""")

def log(msg: str):
    print(f"{GREEN}[+]{RESET} {msg}")

def warn(msg: str):
    print(f"{YELLOW}[!]{RESET} {msg}")

def err(msg: str):
    print(f"{RED}[-]{RESET} {msg}")

def section(title: str):
    print(f"\n{BOLD}{CYAN}── {title} {'─' * (40 - len(title))}{RESET}")

# ─── CONTROLLI PRELIMINARI ────────────────────────────────────────────────────

def check_git():
    result = subprocess.run(["which", "git"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        err("git non trovato. Installalo con: sudo apt install git -y")
        sys.exit(1)
    log("git disponibile.")

def ask_destination() -> Path:
    print(f"\n{BOLD}Directory di destinazione{RESET} (lascia vuoto per usare la directory corrente)")
    raw = input("  Inserisci il percorso: ").strip()
    if not raw:
        dest = Path.cwd()
    else:
        dest = Path(raw).expanduser().resolve()

    if not dest.exists():
        warn(f"La directory '{dest}' non esiste. La creo...")
        dest.mkdir(parents=True)

    log(f"Directory di destinazione: {dest}")
    return dest

# ─── CLONE ────────────────────────────────────────────────────────────────────

def clone_repo(repo: dict, dest: Path):
    name    = repo["name"]
    url     = repo["url"]
    target  = dest / name

    section(f"Clone — {name}")
    log(f"URL: {url}")

    if target.exists():
        warn(f"La directory '{target}' esiste già.")
        choice = input("  Vuoi fare un pull per aggiornare? [s/N] ").strip().lower()
        if choice == "s":
            log("Eseguo git pull...")
            result = subprocess.run(
                ["git", "-C", str(target), "pull"],
                text=True
            )
            if result.returncode == 0:
                log(f"'{name}' aggiornato.")
            else:
                warn(f"git pull fallito per '{name}'.")
        else:
            warn(f"Salto '{name}'.")
        return

    log(f"Clono in: {target}")
    result = subprocess.run(
        ["git", "clone", url, str(target)],
        text=True
    )

    if result.returncode == 0:
        log(f"'{name}' clonato con successo.")
    else:
        err(f"Clone di '{name}' fallito (exit {result.returncode}).")
        sys.exit(result.returncode)

# ─── RIEPILOGO ────────────────────────────────────────────────────────────────

def summary(dest: Path):
    section("RIEPILOGO")
    print(f"\n  {YELLOW}Repository clonati in: {BOLD}{dest}{RESET}\n")
    for repo in REPOS:
        target = dest / repo["name"]
        status = f"{GREEN}✔{RESET}" if target.exists() else f"{RED}✘{RESET}"
        print(f"  {status} {repo['name']}")
        if target.exists():
            print(f"      {target}")
    print()

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    banner()
    check_git()
    dest = ask_destination()

    for repo in REPOS:
        clone_repo(repo, dest)

    summary(dest)

if __name__ == "__main__":
    main()
