from .base import Dependency, ReleaseDownload, CMakeBuilder

from kiwixbuild.utils import Remotefile


class Pugixml(Dependency):
    name = "pugixml"

    class Source(ReleaseDownload):
        # The upstream tarball has no directory entries, so its root cannot be auto-detected.
        archive_top_dir = "pugixml-1.16"
        archive = Remotefile(
            "pugixml-1.16.tar.gz",
            "4cee1ca4aad395170f4c7a07824f3bdd41f28316c6e1e1090a1425b278ec0b4b",
            "https://dev.kiwix.org/kiwix-build/pugixml-1.16.tar.gz" # https://github.com/zeux/pugixml/releases/download/v1.16/pugixml-1.16.tar.gz
        )

    class Builder(CMakeBuilder):
        def get_env(self, *, cross_comp_flags, cross_compilers, cross_path):
            env = super().get_env(
                cross_comp_flags=cross_comp_flags,
                cross_compilers=cross_compilers,
                cross_path=cross_path,
            )
            if self.buildEnv.configInfo.build.endswith("_musl"):
                # Musl target libraries can shadow the host libstdc++ loaded by CMake.
                env.pop("LD_LIBRARY_PATH", None)
            return env

        @property
        def configure_options(self):
            shared = not self.buildEnv.configInfo.static
            yield f"-DBUILD_SHARED_LIBS={'ON' if shared else 'OFF'}"
            yield "-DCMAKE_POSITION_INDEPENDENT_CODE=ON"
