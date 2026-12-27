from os import environ

from .base import Dependency, NoopSource, NoopBuilder
from .googletest import googletest_deps

from kiwixbuild._global import neutralEnv


class AllBaseDependencies(Dependency):
    name = "alldependencies"

    Source = NoopSource

    class Builder(NoopBuilder):
        @classmethod
        def get_dependencies(cls, configInfo, allDeps):
            if configInfo.build == "wasm" or environ.get("OS_NAME", "").endswith("manylinux"):
                return ["zlib", "lzma", "zstd", "icu4c", "xapian-core"]

            if neutralEnv("distname") == "Windows":
                base_deps = [
                    "zlib",
                    "zstd",
                    "xapian-core",
                    "zim-testing-suite",
                    "icu4c",
                    "boost",
                    "docoptcpp",
                ]

                if not configInfo.name.endswith("_dyn"):
                    base_deps += [
                        "pugixml",
                        "libcurl",
                        "mustache",
                        "libmicrohttpd",
                    ]

                if configInfo.name.endswith("_mixed"):
                    base_deps += [
                        "libtorrent",
                    ]
            else:
                base_deps = [
                    "zlib",
                    "lzma",
                    "zstd",
                    "xapian-core",
                    "pugixml",
                    "libcurl",
                    "icu4c",
                    "mustache",
                    "libmicrohttpd",
                    "zim-testing-suite",
                ]
                # Add specific dependencies depending of the config
                if configInfo.build not in ("android", "ios", "macos"):
                    # For zimtools
                    base_deps += ["docoptcpp", "libmagic", "gumbo"]
                    # kiwix-desktop is only built with native_dyn, and not on Darwin
                    if (
                        configInfo.name == "native_dyn"
                        and neutralEnv("distname") != "Darwin"
                    ):
                        base_deps += ["libtorrent"]
            base_deps += googletest_deps(configInfo)
            return base_deps
