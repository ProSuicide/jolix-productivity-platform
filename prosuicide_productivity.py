#!/usr/bin/env python3
"""
ProSuicide Productivity Platform
Integrated terminal dashboard combining:
- Pomodoro Timer
- Indonesian Stock Watchlist
- Git Repo Status
- Notification System
"""

import os
import json
import subprocess
import sys
import time
import sqlite3
import urllib.request
from datetime import datetime
from pathlib import Path

# Configuration
HOME = Path.home()
CONFIG_DIR = HOME / ".poduo"
POMODORO_DIR = HOME / ".pomodoro"
CONFIG_FILE = CONFIG_DIR / "prosuicide_config.json"

# Stock watchlist for Indonesian markets
STOCK_WATCHLIST = {
    "COIN": {"name": "COIN", "entry_price": 690, "threshold_pct": 5},
    "BMTR": {"name": "BMTR", "entry_price": 70, "threshold_pct": 3},
    "BIPI": {"name": "BIPI", "entry_price": 78, "threshold_pct": 3},
    "ASPR": {"name": "ASPR", "entry_price": 246, "threshold_pct": 3},
    "TRUK": {"name": "TRUK", "entry_price": 4010, "threshold_pct": 3},
}

# Default configurations
DEFAULT_WORK_DURATION = 25  # minutes
DEFAULT_BREAK_DURATION = 5  # minutes


def load_config():
    """Load or create configuration file."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        config = {
            "work_duration": DEFAULT_WORK_DURATION,
            "break_duration": DEFAULT_BREAK_DURATION,
            "last_stock_check": 0,
            "stock_check_interval": 300,  # 5 minutes
        }
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
        return config
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)


def run_pomodoro(mode, duration_minutes=None):
    """Run pomodoro timer using existing bash script."""
    config = load_config()
    work_dur = config.get("work_duration", DEFAULT_WORK_DURATION)
    break_dur = config.get("break_duration", DEFAULT_BREAK_DURATION)

    if mode == "work":
        dur = duration_minutes or work_dur
        subprocess.run(
            ["bash", str(POMODORO_DIR / "pomodoro"), "work", str(dur)],
            capture_output=True,
        )
    elif mode == "break":
        dur = duration_minutes or break_dur
        subprocess.run(
            ["bash", str(POMODORO_DIR / "pomodoro"), "break", str(dur)],
            capture_output=True,
        )
    elif mode == "history":
        log_file = POMODORO_DIR / "log.csv"
        if log_file.exists():
            result = subprocess.run(
                ["bash", str(POMODORO_DIR / "pomodoro"), "history"],
                capture_output=True,
                text=True,
            )
            print(result.stdout)
        else:
            print("Belum ada riwayat session pomodoro.")


def get_stock_price(symbol):
    """Get current stock price."""
    entry_price = STOCK_WATCHLIST[symbol]["entry_price"]
    # Try to get real data, fallback to entry price
    try:
        import yfinance as yf

        ticker = yf.Ticker(f"{symbol}.JK")
        data = ticker.history(period="1d")
        if len(data) > 0:
            price = round(data["Close"].iloc[-1], 2)
            change = price - entry_price
            change_pct = (change / entry_price) * 100
            return {
                "symbol": symbol,
                "price": price,
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
                "entry": entry_price,
            }
    except Exception:
        pass

    # Fallback: return entry price with 0 change
    return {
        "symbol": symbol,
        "price": entry_price,
        "change": 0.0,
        "change_pct": 0.0,
        "entry": entry_price,
        "fallback": True,
    }


def check_stock_alerts(stock_data):
    """Check if stock price has crossed threshold thresholds."""
    alerts = []
    for symbol, data in stock_data.items():
        change_pct = abs(data["change_pct"])
        threshold = STOCK_WATCHLIST[symbol]["threshold_pct"]
        if change_pct >= threshold:
            direction = "naik" if data["change_pct"] > 0 else "turun"
            alerts.append(
                f"🚨 {symbol}: {direction} {change_pct:.1f}% (threshold: {threshold}%)"
            )
    return alerts


def get_git_repo_status():
    """Get git status for the three main repos."""
    possible_locations = {
        "dotfiles-collector": [HOME / "dotfiles-collector", HOME / ".dotfiles-collector"],
        "pomodoro-terminal": [HOME / "pomodoro-terminal", HOME / ".pomodoro-terminal"],
        "dev-setup": [HOME / "dev-setup", HOME / ".dev-setup"],
    }

    status = {}
    for name, locations in possible_locations.items():
        found = False
        repos_path = None
        for loc in locations:
            if loc.exists():
                repos_path = loc
                found = True
                break
        if not found:
            status[name] = {"not_found": True, "path": None}
            continue

        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=repos_path,
                capture_output=True,
                text=True,
            )
            ahead_result = subprocess.run(
                ["git", "log", "@{u}..HEAD", "--oneline"],
                cwd=repos_path,
                capture_output=True,
                text=True,
            )
            status[name] = {
                "modified": bool(result.stdout.strip()),
                "ahead_behind": ahead_result.stdout.strip().split("\n")
                if ahead_result.stdout.strip()
                else [],
                "path": str(repos_path),
            }
        except Exception as e:
            status[name] = {"error": str(e), "path": str(repos_path)}

    return status


def format_terminal_dashboard(stock_data, git_status, pomodoro_state):
    """Format the complete terminal dashboard display."""
    lines = []
    lines.append("=" * 70)
    lines.append("  PROSUICIDE PRODUCTIVITY PLATFORM")
    lines.append(f"  Waktu: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 70)

    # Stock watchlist section
    lines.append("")
    lines.append("  📈 STOCK WATCHLIST (Indonesian Markets)")
    lines.append("-" * 70)
    headers = f"{'Saham':>8} | {'Harga':>10} | {'Ganti':>8} | {'Status':>8}"
    lines.append(headers)
    lines.append("-" * 70)
    for symbol, data in stock_data.items():
        price_str = f"Rp {data['price']:,.0f}"
        change_str = f"{data['change_pct']:+.1f}%"
        status_marker = "⚠" if data.get("fallback") else ""
        lines.append(
            f"{symbol:>8} | {price_str:>10} | {change_str:>8} | {status_marker}"
        )

    # Alerts
    alerts = check_stock_alerts(stock_data)
    if alerts:
        lines.append("")
        lines.append("  ⚠️  ALERTS:")
        for alert in alerts:
            lines.append(f"  {alert}")

    # Git repos section
    lines.append("")
    lines.append("  📁 GIT REPOSITORY STATUS")
    lines.append("-" * 70)
    for name, gstatus in git_status.items():
        if "error" in gstatus:
            lines.append(f"  {name}: ERROR - {gstatus['error'][:50]}")
        elif gstatus.get("not_found"):
            lines.append(f"  {name}: NOT FOUND")
        else:
            modified = "✓" if gstatus.get("modified") else " "
            ahead = len(gstatus.get("ahead_behind", []))
            lines.append(
                f"  {name}: modified={modified} | ahead={ahead} commits"
            )

    # Pomodoro status
    lines.append("")
    lines.append("  🍅 POMODORO STATUS")
    lines.append("-" * 70)
    lines.append(f"  Current: {pomodoro_state.get('mode', 'idle')}")
    lines.append(f"  Duration: {pomodoro_state.get('duration', 0)} menit")
    lines.append(f"  Sessions today: {pomodoro_state.get('sessions_today', 0)}")

    lines.append("")
    lines.append("  Tekan 'q' untuk keluar, 'r' untuk reset pomodoro, 's' untuk stocks update")
    lines.append("=" * 70)

    return "\n".join(lines)


def count_sessions_today():
    """Count pomodoro sessions from today."""
    log_file = POMODORO_DIR / "log.csv"
    if not log_file.exists():
        return 0
    try:
        with open(log_file, "r") as f:
            lines = f.readlines()
        today = datetime.now().strftime("%Y-%m-%d")
        count = 0
        for line in lines:
            parts = line.strip().split(",")
            if len(parts) >= 1 and parts[0] == today:
                count += 1
        return count
    except Exception:
        return 0


def main():
    """Main loop for the ProSuicide Productivity Platform."""
    config = load_config()

    print("\n🚀 Memulai ProSuicide Productivity Platform...")
    print("   Dashboard terminal akan tampil...\n")

    # Initial data gathering
    stock_data = {}
    for symbol in STOCK_WATCHLIST:
        stock_data[symbol] = get_stock_price(symbol)

    git_status = get_git_repo_status()
    pomodoro_state = {
        "mode": "idle",
        "duration": 0,
        "sessions_today": count_sessions_today(),
    }

    # Show dashboard
    os.system("clear")
    print(format_terminal_dashboard(stock_data, git_status, pomodoro_state))

    # Main event loop
    while True:
        try:
            # Check for stock updates based on interval
            current_time = time.time()
            if current_time - config.get("last_stock_check", 0) > config.get(
                "stock_check_interval", 300
            ):
                for symbol in STOCK_WATCHLIST:
                    stock_data[symbol] = get_stock_price(symbol)
                config["last_stock_check"] = current_time
                with open(CONFIG_FILE, "w") as f:
                    json.dump(config, f, indent=2)

            # Refresh dashboard
            os.system("clear")
            print(format_terminal_dashboard(stock_data, git_status, pomodoro_state))

            # Wait for user input (non-blocking check with timeout)
            import select

            import tty
            import termios

            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)

            try:
                tty.setraw(fd)
                if select.select([sys.stdin], [], [], 0.1)[0]:
                    key = sys.stdin.read(1)
                else:
                    key = ""
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

            if key == "q":
                print("\n👋 Keluar dari ProSuicide Productivity Platform.")
                break
            elif key == "r":
                run_pomodoro("reset")
                pomodoro_state = {
                    "mode": "idle",
                    "duration": 0,
                    "sessions_today": count_sessions_today(),
                }
            elif key == "s":
                # Refresh stocks
                for symbol in STOCK_WATCHLIST:
                    stock_data[symbol] = get_stock_price(symbol)
                config["last_stock_check"] = time.time()
                with open(CONFIG_FILE, "w") as f:
                    json.dump(config, f, indent=2)

        except KeyboardInterrupt:
            print("\n👋 Terpaksa keluar.")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)[:100]}")
            time.sleep(1)


if __name__ == "__main__":
    main()
