# LinkedIn Bot

A Discord bot that logs daily scores to an Excel file (`data.xlsx`) and ranks players by day, month and all time.

**Lower is better** for both scores and ranking points.

## Commands

| Command                        | What it does                                                                                               | Example                                |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| `!log <scores>`                | Log the scores. Names: `a`, `k`, `s`, `m`, `d`, `vk`. Omitted names get 67.                                | `!log a7 k8 d5 s10 m11 vk13`           |
| `!today`                       | Show today's scores.                                                                                       | `!today`                               |
| `!yesterday`                   | Show yesterday's scores.                                                                                   | `!yesterday`                           |
| `!day <YYYY-MM-DD>`            | Show the scores for a specific day.                                                                        | `!day 2026-10-11`                      |
| `!month [month or year-month]` | Show the ranking for a month (defaults to the current month).                                              | `!month`, `!month 9`, `!month 2026-09` |
| `!goat`                        | Show the all-time (goat) ranking.                                                                          | `!goat`                                |
| `!getexcel`                    | Download the currently saved Excel file.                                                                   | `!getexcel`                            |
| `!pushexcel`                   | Attach an `.xlsx` file to replace the saved data. Sends the previous file first. For fixing mistakes only! | `!pushexcel` + attachment              |
| `!help`                        | Show the command guide.                                                                                    | `!help`                                |

### How ranking works

- Each day, players are ranked by score: the lowest score gets 0 points, the next gets 1, and so on.
- `!month` adds up each player's daily points for that month.
- `!goat` totals each player's scores per month, ranks each month the same way, and adds up those monthly points.
- Ties share points: scores 5, 5, 8 earn 0, 0, 1.

## Setup

1. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the same folder as `script.py`:
   ```
   DISCORD_TOKEN=your-bot-token-here
   ```
3. Enable the **Message Content Intent** for your bot in the Discord Developer Portal.
4. Run the bot:
   ```bash
   python script.py
   ```
