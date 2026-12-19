"""changes environ variables to build from default (main) in schedule runs"""

import os
import re
import sys

is_tag = re.match(r"^refs/tags/r_([0-9]+)$", os.getenv("GITHUB_REF", "-"))
is_schedule = os.getenv("GITHUB_EVENT_NAME") == "schedule"
is_release = is_tag and not is_schedule


def print_env():
    for key in env_keys:
        print(f"- {key}={os.getenv(key)}")


env_keys = [key for key in os.environ if key.startswith("REF_")]

if is_release:
    print(
        f"Release requested: {os.getenv('GITHUB_REF', 'no ref')} "
        f"via {os.getenv('GITHUB_EVENT_NAME', 'no event')}."
    )
    print("Keeping workflow-defined environ:")
    print_env()
    sys.exit(0)
else:
    print(
        f"Requesting a nightly: {os.getenv('GITHUB_REF', 'no ref')} "
        f"via {os.getenv('GITHUB_EVENT_NAME', 'no event')}"
    )
    print_env()
    print("Clearing environ as to use kiwix-build defaults…")
    with open(os.getenv("GITHUB_ENV", "-"), "a") as fh:
        fh.writelines(f"{key}=\n" for key in env_keys)
