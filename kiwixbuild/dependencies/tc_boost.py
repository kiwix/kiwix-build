import os
import platform

from .base import Dependency, ReleaseDownload, Builder
from kiwixbuild.utils import Remotefile, run_command

pj = os.path.join


def b2_command(buildEnv):
    """Boost Build (b2), as installed by the boost dependency, along with the
    build properties shared by boost and the libraries built on top of it"""
    properties = [
        "runtime-link=shared",
        "variant=release",
        "threading=multi",
        "--layout=system",
    ]
    if platform.system() == "Windows":
        return [
            pj(buildEnv.toolchain_dir, "b2.exe"),
            "toolset=msvc",
            "link=static",
            *properties,
        ]

    # On Linux the default toolset of the host is used
    static = buildEnv.configInfo.static
    command = [
        pj(buildEnv.toolchain_dir, "bin", "b2"),
        f"link={'static' if static else 'shared'}",
        "cxxstd=17",
        f"--libdir={pj(buildEnv.install_dir, buildEnv.libprefix)}",
        *properties,
    ]
    if static:
        command += ["cflags=-fPIC", "cxxflags=-fPIC"]
    return command


class Boost(Dependency):
    dont_skip = True
    neutral = False
    name = "boost"

    class Source(ReleaseDownload):
        archive = Remotefile(
            "boost_1_92_0.tar.bz2",
            "5c1d40cb8e19adbf740a4ec2da35b3e58f3f5804b1dce44deb53df72193cbc6c",
            "https://archives.boost.io/release/1.92.0/source/boost_1_92_0.tar.bz2",
        )

    class Builder(Builder):
        def _setup_boost_build(self, context):
            # b2 is installed per config, while the sources are shared
            context.try_skip(self.buildEnv.toolchain_dir)
            bootstrap_script_dir = pj(self.source_path, "tools", "build")
            if platform.system() == "Windows":
                bootstrap_command = [
                    pj(bootstrap_script_dir, "bootstrap.bat"),
                    "msvc"
                ]
                b2 = pj(bootstrap_script_dir, "b2.exe")
            else:
                bootstrap_command = [pj(bootstrap_script_dir, "bootstrap.sh")]
                b2 = pj(bootstrap_script_dir, "b2")
            env = self.buildEnv.get_env(
                cross_comp_flags=False, cross_compilers=False, cross_path=False
            )
            run_command(bootstrap_command, bootstrap_script_dir, context, env=env)

            b2_self_install_command = [
                b2,
                f"--prefix={self.buildEnv.toolchain_dir}",
                "install"
            ]
            run_command(b2_self_install_command, bootstrap_script_dir, context, env=env)

        def _build_libs(self, context):
            context.try_skip(self.build_path)
            env = self.buildEnv.get_env(
                cross_comp_flags=False, cross_compilers=False, cross_path=False
            )

            command = [
                *b2_command(self.buildEnv),
                f"--prefix={self.buildEnv.install_dir}",
                f"--build-dir={self.build_path}",
                "--with-regex",
                "--with-system",
                "install"
            ]
            run_command(command, self.source_path, context, env=env)

        def build(self):
            self.command("setup_boost_build", self._setup_boost_build)
            self.command("build_libs", self._build_libs)
