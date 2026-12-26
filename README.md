# Raspberry Pi Temp Alarm

A small Python script that sends a Discord message when your Raspberry Pi gets too hot.

## Features

- Checks the CPU temperature every 50 seconds
- Sends one message per alarm instead of spamming the channel
- Tries again if a message could not be sent

## Requirements

- Raspberry Pi with Raspberry Pi OS (needs `vcgencmd`)
- Python 3 and the `requests` package
- A Discord webhook URL (channel settings > Integrations > Webhooks)
- Optional: `tmux` to keep the script running in the background

## Installation

```bash
sudo apt install -y git python3-requests tmux
git clone <https://github.com/obvluuv-spec/temp_alarm.git> temp-alarm
cd temp-alarm
nano webhook_url.txt    # paste your webhook URL
chmod 600 webhook_url.txt
```

## Usage

```bash
python3 temp_alarm.py
```

The script runs until you stop it with `Ctrl+C` and prints nothing while everything is fine.
To trigger a test message, temporarily set `TEMP_LIMIT = 30` and `TEMP_RESET = 25`.

### Keep it running with tmux

A script started over SSH normally stops when you close the connection. `tmux` keeps the terminal session alive in the background.

```bash
tmux new -s temp-alarm      # create a session
python3 temp_alarm.py       # start the script inside it
```

Press `Ctrl+B`, release, then press `D` to detach. The script keeps running and you can close SSH.

| Command | Description |
|---|---|
| `tmux ls` | List running sessions |
| `tmux attach -t temp-alarm` | Return to the session |
| `tmux kill-session -t temp-alarm` | Stop the script and close the session |

**Note:** tmux sessions do not survive a reboot. Start the script again after restarting the Raspberry Pi.

## Configuration

Change these values at the top of `temp_alarm.py`, then restart the script:

| Variable | Default | Description |
|---|---|---|
| `TEMP_LIMIT` | `60` | Sends an alarm at this temperature (°C) or above |
| `TEMP_RESET` | `55` | Re-arms the alarm below this temperature (°C) |
| `INTERVAL` | `50` | Seconds between two checks |

Keep `TEMP_RESET` a few degrees below `TEMP_LIMIT`.

## How it works

```mermaid
flowchart TD
    A([Start]) --> B[Read CPU temperature]
    B --> C{"Temp ≥ 60 °C and no alarm sent yet?"}
    C -- Yes --> D[Send Discord message]
    D --> E{Sent successfully?}
    E -- Yes --> F[Remember: alarm sent]
    E -- No --> G[Print error, retry next round]
    C -- No --> H{"Temp < 55 °C?"}
    H -- Yes --> I[Re-arm alarm]
    H -- No --> J[Wait 50 seconds]
    F --> J
    G --> J
    I --> J
    J --> B
```

The gap between the two limits (hysteresis) prevents repeated messages when the temperature hovers around 60 °C.

## Security

Never commit `webhook_url.txt`. Anyone with the URL can post to your channel. If it leaks, delete the webhook in Discord and create a new one.
