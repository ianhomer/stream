# Log your steps

Where no script does a step, log it once it is done, or has failed, so that
`steps.py show` can follow the work:

```bash
python3 <skill-dir>/../common/steps.py log --skill <skill> --step <step> --status done --level info
```

Run it from the change's worktree. `<skill-dir>` is the base directory of the
skill you are running, and `<skill>` is its name. Add `--pr <number>` once there
is a PR, and give `--status failed` for a step that failed.

The skill says which steps to log. The scripts log their own, so don't log
those.

If it fails, carry on. The script drops the step if `STREAM_LOG_LEVEL` is `warn`
or `error`.
