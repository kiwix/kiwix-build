from .base import Dependency, GitClone, ReleaseDownload, MakeBuilder, MesonBuilder

from kiwixbuild.utils import Remotefile
from kiwixbuild._global import neutralEnv

import platform


class Xapian(Dependency):
    name = "xapian-core"

    if platform.system() == "Windows":

        class Source(GitClone):
            git_remote = "https://github.com/openzim/xapian-meson.git"
            git_dir = "xapian-core"

        class Builder(MesonBuilder):
            configure_options = [
                "-Denable-sse=false",
                "-Denable-backend-chert=false",
                "-Denable-backend-remote=false",
            ]
            subsource_dir = "xapian-core"

            @classmethod
            def get_dependencies(cls, configInfo, allDeps):
                return ["zlib"]

    else:

        class Source(ReleaseDownload):
            archive = Remotefile(
                "xapian-core-1.4.26.tar.xz",
                "9e6a7903806966d16ce220b49377c9c8fad667c8f0ffcb23a3442946269363a7",
                "https://oligarchy.co.uk/xapian/1.4.26/xapian-core-1.4.26.tar.xz",
            )

        class Builder(MakeBuilder):
            configure_options = [
                "--disable-sse",
                "--disable-backend-chert",
                "--disable-backend-remote",
                "--disable-documentation",
            ]
            configure_env = {
                "_format_LDFLAGS": "{env.LDFLAGS} -L{buildEnv.install_dir}/{buildEnv.libprefix}",
                "_format_CXXFLAGS": "{env.CXXFLAGS} -O3 -I{buildEnv.install_dir}/include",
            }

            @classmethod
            def get_dependencies(cls, configInfo, allDeps):
                deps = ["zlib", "lzma"]
                if configInfo.build == "wasm" or neutralEnv("distname") == "Darwin":
                    return deps
                return deps + ["uuid"]
