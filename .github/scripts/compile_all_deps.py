#!/usr/bin/env python3

import os

from common import (
    run_kiwix_build,
    make_deps_archive,
    upload,
    COMPILE_CONFIG,
    DEV_BRANCH,
    read_versions_from_fs,
)
from build_definition import select_build_targets, DEPS

for target in select_build_targets(DEPS):
    run_kiwix_build(target, config=COMPILE_CONFIG, build_deps_only=True)
    # read project versions guess in kiwix-build via its JSON export
    read_versions_from_fs()
    archive_file = make_deps_archive(target=target)
    if DEV_BRANCH:
        destination = "/data/tmp/ci/dev_preview/" + DEV_BRANCH
    else:
        destination = "/data/tmp/ci"
    upload(archive_file, "kiwix-build@tmp.kiwix.org:30522", destination)
    os.remove(str(archive_file))
