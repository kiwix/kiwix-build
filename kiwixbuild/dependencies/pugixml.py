from .base import Dependency, ReleaseDownload, CMakeBuilder

from kiwixbuild.utils import Remotefile


class Pugixml(Dependency):
    name = "pugixml"

    class Source(ReleaseDownload):
        archive = Remotefile(
            "pugixml-1.16.tar.gz",
            "4cee1ca4aad395170f4c7a07824f3bdd41f28316c6e1e1090a1425b278ec0b4b",
            "https://github.com/zeux/pugixml/releases/download/v1.16/pugixml-1.16.tar.gz"
        )

    class Builder(CMakeBuilder):
        @property
        def configure_options(self):
            shared = not self.buildEnv.configInfo.static
            yield f"-DBUILD_SHARED_LIBS={'ON' if shared else 'OFF'}"
            yield "-DCMAKE_POSITION_INDEPENDENT_CODE=ON"
