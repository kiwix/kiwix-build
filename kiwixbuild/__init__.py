#!/usr/bin/env python3

import os, sys
import argparse



from .dependencies import Dependency
from .configs import ConfigInfo
from .builder import Builder


from .flatpak_builder import FlatpakBuilder
from . import _global
from . import buildenv
from .versions import release_versions
from .utils import get_latest_release_for


def get_default_ref_from_env(project: str) -> str:
    return os.getenv(f"REF_{project.replace('-', '_')}") or "main"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "target",
        default="kiwix-tools",
        nargs="?",
        metavar="TARGET",
        choices=Dependency.all_deps.keys(),
    )
    parser.add_argument(
        "--working-dir",
        default=".",
        help=(
            "Directory where kiwix-build puts all its files "
            "(source, archive and build)\n"
            "working-dir can be absolute path or a relative (to cwd) one."
        ),
    )
    parser.add_argument(
        "--build-dir",
        default=".",
        help=(
            "Directory where kiwix-build puts all build files.\n"
            "build-dir can be absolute path or a relative (to working-dir) one."
        ),
    )
    parser.add_argument("--libprefix", default=None)
    parser.add_argument(
        "--config", choices=ConfigInfo.all_configs, default="native_dyn"
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help=(
            "Print all logs on stdout instead of in specific" " log files per commands"
        ),
    )
    parser.add_argument(
        "--hide-progress",
        action="store_false",
        dest="show_progress",
        help="Hide intermediate progress information.",
    )
    parser.add_argument(
        "--skip-source-prepare",
        action="store_true",
        help="Skip the source download part",
    )
    parser.add_argument(
        "--build-deps-only",
        action="store_true",
        help="Build only the dependencies of the specified target.",
    )
    parser.add_argument(
        "--build-nodeps",
        action="store_true",
        help="Build only the target, not its dependencies.",
    )
    parser.add_argument(
        "--no-force-build",
        action="store_true",
        help="Disable forced building of targets",
    )
    parser.add_argument(
        "--make-dist",
        action="store_true",
        help="Build distrubution (dist) source archive",
    )
    parser.add_argument(
        "--make-release", action="store_true", help="Build a release version"
    )
    subgroup = parser.add_argument_group("advanced")
    subgroup.add_argument(
        "--no-cert-check",
        action="store_true",
        help="Skip SSL certificate verification during download",
    )
    subgroup.add_argument(
        "--clean-at-end",
        action="store_true",
        help="Clean all intermediate files after the (successfull) build",
    )
    subgroup.add_argument(
        "--dont-install-packages",
        action="store_true",
        help="Do not try to install packages before compiling",
    )
    subgroup.add_argument(
        "--assume-packages-installed",
        action="store_true",
        help="Assume required system packages are installed; skip checking and installing them",
    )
    subgroup.add_argument(
        "--android-arch",
        action="append",
        help=(
            "Specify the architecture to build for android application/libraries.\n"
            "Can be specified several times to build for several architectures.\n"
            "If not specified, all architectures will be build."
        ),
    )
    subgroup.add_argument(
        "--ios-arch",
        action="append",
        help=(
            "Specify the architecture to build for ios application/libraries.\n"
            "Can be specified several times to build for several architectures.\n"
            "If not specified, all architectures will be build."
        ),
    )
    subgroup.add_argument(
        "--fast-clone",
        action="store_true",
        help=(
            "Do not clone the whole repository.\n"
            "This is useful for one shot build but it is not recommended if you want "
            "to develop with the cloned sources."
        ),
    )
    subgroup.add_argument(
        "--use-target-arch-name",
        action="store_true",
        help=(
            "Name the build directory using the arch name instead of the config name.\n"
            "Different configs may create binary for the same arch so this option is "
            "not recommended when working with several config on the same computer.\n"
            "However, when generating dependencies for other it is better to have a "
            "directory named using the target instead of the used config.\n"
            "Intended to be used in CI only."
        ),
    )
    subgroup.add_argument(
        "--get-build-dir", action="store_true", help="Print the output directory."
    )

    versions = parser.add_argument_group("versions", description="Specify versions of our projects to pull")
    for project in release_versions:
        versions.add_argument(
            f"--with-{project}",
            dest=f"ref_{project.replace('-', '_')}",
            default=get_default_ref_from_env(project),
            help=(
                f"{project} version to fetch and build. "
                f"Defaults to the value of the envvar REF_{project.replace('-', '_')} "
                f"(current value: `{get_default_ref_from_env(project)}`) "
                "or `main` if that envvar is not set. "
                "Special value `+latest` uses latest release from Gihub"
            )
        )

    options = parser.parse_args()

    if not options.android_arch:
        options.android_arch = ["arm", "arm64", "x86", "x86_64"]
    if not options.ios_arch:
        options.ios_arch = ["arm64", "simulator_arm64", "simulator_x86_64"]

    return options


def main():
    options = parse_args()
    # convert +release special value for --with option into actual value
    for project in release_versions:
        if getattr(options, f"ref_{project.replace('-', '_')}").lower() == "+release":
            setattr(options, f"ref_{project.replace('-', '_')}", get_latest_release_for(project))

    options.working_dir = os.path.abspath(options.working_dir)
    _global.set_options(options)
    neutralEnv = buildenv.NeutralEnv(options.get_build_dir)
    _global.set_neutralEnv(neutralEnv)
    if options.config == "flatpak":
        builder = FlatpakBuilder()
    else:
        builder = Builder()
    if options.get_build_dir:
        print(ConfigInfo.get_config(options.config).buildEnv.build_dir)
    else:
        builder.run()
