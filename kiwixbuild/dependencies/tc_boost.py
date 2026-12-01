from .base import Dependency, ReleaseDownload, Builder
from kiwixbuild.utils import Remotefile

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
        def build(self):
            pass
