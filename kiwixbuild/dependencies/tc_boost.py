import os

from .base import Dependency, ReleaseDownload, Builder
from kiwixbuild.utils import Remotefile, run_command

pj = os.path.join


class Boost(Dependency):
    dont_skip = True
    neutral = False
    name = "boost"

    class Source(ReleaseDownload):
        archive = Remotefile(
            "boost_1_92_0.zip",
            "c46baee75ed4b558cf6553630d0615a147ed582812917b57e6f0839d1954549f",
            "https://archives.boost.io/release/1.92.0/source/boost_1_92_0.zip",
        )

    class Builder(Builder):
        def _setup_boost_build(self, context):
            # b2 is installed per config, while the sources are shared
            context.try_skip(self.buildEnv.toolchain_dir)
            bootstrap_script_dir = pj(self.source_path, "tools", "build")
            bootstrap_command = [
                pj(bootstrap_script_dir, "bootstrap.bat"),
                "msvc"
            ]
            env = self.buildEnv.get_env(
                cross_comp_flags=False, cross_compilers=False, cross_path=False
            )
            run_command(bootstrap_command, bootstrap_script_dir, context, env=env)

            b2_self_install_command = [
                pj(bootstrap_script_dir, "b2.exe"),
                f"--prefix={self.buildEnv.toolchain_dir}",
                "install"
            ]
            run_command(b2_self_install_command, bootstrap_script_dir, context, env=env)

        def _build_libs(self, context):
            context.try_skip(self.build_path)
            env = self.buildEnv.get_env(
                cross_comp_flags=False, cross_compilers=False, cross_path=False
            )

            b2_command = [
                pj(self.buildEnv.toolchain_dir, "b2.exe"),
                f"--prefix={self.buildEnv.install_dir}",
                f"--build-dir={self.build_path}",
                "toolset=msvc",
                "link=static",
                "runtime-link=shared",
                "variant=release",
                "threading=multi",
                "--layout=system",
                "--with-regex",
                "--with-system",
                "install"
            ]
            run_command(b2_command, self.source_path, context, env=env)

        def build(self):
            self.command("setup_boost_build", self._setup_boost_build)
            self.command("build_libs", self._build_libs)
