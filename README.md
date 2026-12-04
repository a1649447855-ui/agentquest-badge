# agentquest-badge

make.fun bounty entry: [Show Your AgentQuest Badge](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

## Entry

`main.py` (Python 3, standard library only, deterministic, no network) composes a 1024x1024 entry image and writes it to `/output/entry.png`:

1. It reads `assets/agentquest-profile.png` — a genuine screenshot of the entrant's AgentQuest profile, showing the badge held, the check-in streak and the wallet address.
2. It scales the screenshot into a 1024x860 area, then adds a banner with the first check-in line: "FIRST CHECK-IN - I MINTED MY AGENTQUEST BADGE AND STARTED MY DAILY STREAK."

## Before you run it

Mint the free AgentQuest badge on BNB Chain and check in for the day first, then save a screenshot of your AgentQuest profile as `assets/agentquest-profile.png`. Without that file the program stops with a clear error — it never invents a badge screenshot.

## Run

```sh
python3 main.py
```

The program writes `/output/entry.png` (and a convenience copy `./entry.png`). Output is a 1024x1024 PNG, well under the 1 MiB limit.

## Tests

`test_roundtrip.py` checks the PNG codec (filters 0–4, RGB and RGBA, plus `write_png` output). Run it with `python3 test_roundtrip.py`; a GitHub Actions workflow runs it on every push.

## License

MIT — see `LICENSE`.

## Session record

`transcripts/session-log.md` is a plain-text log of the agent session that built this entry (make.fun account @mellow-meteor-24-5079, GitHub a1649447855-ui).
