import os
import shutil

from .base import Builder, Dependency, ReleaseDownload
from kiwixbuild._global import neutralEnv
from kiwixbuild.utils import Remotefile, run_command


class OpenSSL(Dependency):
    name = "openssl"

    class Source(ReleaseDownload):
        archive = Remotefile(
            "openssl-3.5.10.tar.gz",
            "809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03",
            "https://www.openssl.org/source/openssl-3.5.10.tar.gz",
        )

    class Builder(Builder):
        @classmethod
        def get_dependencies(cls, configInfo, allDeps):
            return ["android-ndk"]

        def _get_env(self):
            env = self.get_env(
                cross_comp_flags=True, cross_compilers=True, cross_path=True
            )
            for tool in ("CC", "AR", "RANLIB"):
                env.pop(tool, None)
            env["ANDROID_NDK_ROOT"] = self.buildEnv.configInfo.install_path
            return env

        def _configure(self, context):
            context.try_skip(self.build_path)
            if os.path.exists(self.build_path):
                shutil.rmtree(self.build_path)
            os.makedirs(self.build_path)
            configInfo = self.buildEnv.configInfo
            command = [
                os.path.join(self.source_path, "Configure"),
                f"android-{configInfo.arch}",
                "no-shared",
                "no-tests",
                "no-apps",
                f"--prefix={self.buildEnv.install_dir}",
                f"--libdir={self.buildEnv.libprefix}",
            ]
            run_command(command, self.build_path, context, env=self._get_env())

        def _compile(self, context):
            context.try_skip(self.build_path)
            command = [
                *self.buildEnv.make_wrapper,
                *neutralEnv("make_command"),
                "-j4",
            ]
            run_command(command, self.build_path, context, env=self._get_env())

        def _install(self, context):
            context.try_skip(self.build_path)
            command = [
                *self.buildEnv.make_wrapper,
                *neutralEnv("make_command"),
                "install_sw",
            ]
            run_command(command, self.build_path, context, env=self._get_env())
