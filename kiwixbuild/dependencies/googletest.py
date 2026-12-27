from os import environ

from .base import Dependency, ReleaseDownload, CMakeBuilder

from kiwixbuild.utils import Remotefile


def googletest_deps(configInfo):
    """Return the dependency on googletest for the configs which need it"""
    # manylinux only builds libzim, with a limited set of dependencies
    if environ.get("OS_NAME", "").endswith("manylinux"):
        return []
    # Not in the macOS static configs, because apple_xcframework bundles all
    # their static libraries
    if configInfo.build == "native" or (
        configInfo.build == "macos" and configInfo.mixed
    ):
        return ["googletest"]
    return []


class Googletest(Dependency):
    name = "googletest"

    class Source(ReleaseDownload):
        archive = Remotefile(
            "googletest-1.18.0.tar.gz",
            "6e3191c1455468b3fc35a417fb565c1c5071aee1b7e7f85e30cf48a98d37d8b5",
            "https://github.com/google/googletest/archive/refs/tags/v1.18.0.tar.gz",
        )

    class Builder(CMakeBuilder):
        # Only used by the test binaries, so always linked statically
        configure_options = [
            "-DBUILD_SHARED_LIBS=OFF",
            "-DCMAKE_POSITION_INDEPENDENT_CODE=ON",
            "-DBUILD_GMOCK=OFF",
            # Use the same MSVC runtime (/MD) as the projects built with meson
            "-Dgtest_force_shared_crt=ON",
        ]
