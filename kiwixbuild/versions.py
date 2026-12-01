# This file reference all the versions of the depedencies we use in kiwix-build.

main_project_versions = {
    "libzim": "9.8.2",
    "libkiwix": "14.2.1",
    "kiwix-tools": "3.8.2",
    "zim-tools": "3.8.0",
    "kiwix-desktop": "2.5.1",
}

# This dictionary specifies what we need to build at each release process.
# - Values are integer or None
# - If a project is not in the dict (or None), the project is not released.
# - If release_versions[project] == 0, this is the first time the project is
#   built for this release, so publish src and build archives.
# - If release_versions[project] > 0, release only the build archive with a
#   build postfix.
# To change this dictionary, use the following algorithm:
# - If project version changes, set release_versions[project] = 0
# - Else
#    - If project depedencies have not changed, set it to None and update the
#     `(was ...)`.
#    - Else, increment the value. If no value was present, see `(was ...)`.

release_versions = {
    "libzim": 1,  # Depends on base deps (was None)
    "libkiwix": None,  # Depends on libzim (was 2)
    "kiwix-tools": None,  # Depends on libkiwix and libzim (was 0)
    "zim-tools": None,  # Depends on libzim (was 0)
    "kiwix-desktop": None,  # Depends on libkiwix and libzim (was 0)
}


# This is the "version" of the whole base_deps_versions dict.
# Change this when you change base_deps_versions.
base_deps_meta_version = "28"

base_deps_versions = {
    "zlib": "1.3.1",
    "lzma": "5.2.6",
    "zstd": "1.5.7",
    "docoptcpp": "0.6.2",
    "uuid": "1.47.3",
    "xapian-core": "1.4.26",
    "mustache": "4.1",
    "pugixml": "1.15",
    "libmicrohttpd": "0.9.76",
    "gumbo": "0.14.1",
    "icu4c": "73.2",
    "libaria2": "1.37.0",
    "libmagic": "5.44",
    "android-ndk": "r23c",
    "org.kde": "6.10",
    "io.qt.qtwebengine": "6.10",
    "zim-testing-suite": "0.10.0",
    "emsdk": "3.1.41",
    "boost": "1.92.0",
    "libtorrent": "2.0.16",
}
