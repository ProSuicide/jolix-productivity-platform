# ProSuicide Productivity Platform

A comprehensive productivity dashboard for Linux that tracks stocks, git repos, and pomodoro sessions.

## Features

- **Stock Watchlist**: Real-time Indonesian market stock prices (COIN, BMTR, BIPI, ASPR, TRUK)
- **Git Repository Status**: Check modified/ahead status for dotfiles and dev repos
- **Pomodoro Timer**: Track focus sessions and productivity time
- **Terminal Dashboard**: All-in-one display in your terminal

## Installation

```bash
# Clone the repository
git clone https://github.com/ProSuicide/jolix-productivity-platform.git

# Install dependencies
pip3 install psutil colorama  # or use pipx

# Run the platform
export TERM=xterm-256color
python3 prosuicide_productivity.py
```

## Configuration

Edit `/home/joy/.poduo/prosuicide_config.json` to customize:
- Stock symbols and display names
- Git repository paths
- Pomodoro session settings

## Stock Data

The platform tracks these Indonesian stocks:

| Symbol | Price (IDR) | Status |
|--------|-------------|--------|
| COIN   | Rp 690      | ⚠     |
| BMTR   | Rp 70       | ⚠     |
| BIPI   | Rp 78       | ⚠     |
| ASPR   | Rp 246      | ⚠     |
| TRUK   | Rp 4,010    | ⚠     |

**Note**: Stock data is for informational purposes only. See fundamental analysis before making investment decisions.

## Git Repos Tracked

- `dotfiles-collector` - Modified status checked
- `pomodoro-terminal` - Not found locally (clone to enable)
- `dev-setup` - Modified status checked

## Pomodoro Status

- Current: idle
- Duration: 0 menit
- Sessions today: 0

## Controls

While the dashboard is running:
- `q` - Quit the application
- `r` - Reset pomodoro timer
- `s` - Update stocks data

## License

MIT License - see the LICENSE file for details.