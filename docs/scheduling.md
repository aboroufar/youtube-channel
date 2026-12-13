# Scheduling

The pipeline has no scheduler of its own. The operating system runs `ytp run --all` once a day. That advances every episode that isn't waiting at a review gate, failed, or published. Episodes waiting for you stay put, and you get a notification if `YTP_NOTIFY_WEBHOOK` is set.

Run commands from the project folder, so `episodes/` and `.env` resolve.

## cron (Linux, macOS)

Open the crontab with `crontab -e` and add this line, which runs every day at 07:00:

```
0 7 * * * cd /path/to/youtube-chanel && set -a && . ./.env && set +a && .venv/bin/ytp run --all >> episodes/ytp.log 2>&1
```

`set -a; . ./.env` loads the API keys from `.env` for this run only. To test the line by hand, paste everything after the five time fields into a terminal.

## launchd (macOS)

Save as `~/Library/LaunchAgents/com.ytp.daily.plist`, replace `/path/to/youtube-chanel`, then run `launchctl load ~/Library/LaunchAgents/com.ytp.daily.plist`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.ytp.daily</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/zsh</string><string>-c</string>
    <string>cd /path/to/youtube-chanel &amp;&amp; set -a &amp;&amp; . ./.env &amp;&amp; set +a &amp;&amp; .venv/bin/ytp run --all &gt;&gt; episodes/ytp.log 2&gt;&amp;1</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>7</integer><key>Minute</key><integer>0</integer></dict>
</dict>
</plist>
```

launchd runs a missed job when the Mac wakes; cron does not.

## Exit status

`ytp run --all` exits non-zero if any episode failed. The log shows one line per episode: its new state, why it was skipped, or why it failed.
