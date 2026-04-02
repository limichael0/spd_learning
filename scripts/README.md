# RL Event Scripts

These scripts parse the temporary `RL_EVENT ...` lines emitted by the instrumented SPD fork.

## Current Files

- `rl_event_log.py`
  - parser helpers for extracting structured events from plain-text logs
- `analyze_rl_events.py`
  - CLI summary tool with optional basic plotting

## Usage

From `C:\dev\spd_learning\scripts`:

```powershell
python .\analyze_rl_events.py C:\path\to\spd_log.txt
```

With plotting:

```powershell
python .\analyze_rl_events.py C:\path\to\spd_log.txt --plot
```

## Current Event Types

- `episode_start`
- `ready`
- `action`
- `action_rejected`

## Notes

- This is the first pass of the analysis side.
- The current parser expects plain text logs that contain `RL_EVENT ...` lines.
- As the Java-side logging grows richer, these scripts should evolve with it.
