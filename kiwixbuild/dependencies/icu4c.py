from .base import (
    Dependency,
    ReleaseDownload,
    MakeBuilder,
    Builder as BaseBuilder,
)

from kiwixbuild.utils import pj, SkipCommand, Remotefile, extract_archive
from kiwixbuild._global import get_target_step, neutralEnv
import os, shutil
import fileinput
import platform
from kiwixbuild.versions import base_deps_versions

ICU_VERSION = base_deps_versions["icu4c"]
ICU_MAJOR = ICU_VERSION.split(".")[0]
UNICODE_VERSION = "18.0"
ICU_RELEASE = f"https://github.com/unicode-org/icu/releases/download/release-{ICU_VERSION}"

if platform.system() == "Windows":

    class Icu(Dependency):
        name = "icu4c"
        major = ICU_MAJOR

        class Source(ReleaseDownload):
            archive = Remotefile(
                f"icu4c-{ICU_VERSION}-Win64-MSVC2026.zip",
                "c4ae1cbadb4187007f76f8b1bcf3a10deb699395ab3c74df01362bfdfa0f1ac2",
                f"{ICU_RELEASE}/icu4c-{ICU_VERSION}-Win64-MSVC2026.zip",
            )

        class Builder(BaseBuilder):
            def build(self):
                self.command("copy_headers", self._copy_headers)
                self.command("copy_bins", self._copy_bin)
                self.command("generate_pkg_config", self._generate_pkg_config)

            def _copy_headers(self, context):
                context.try_skip(self.build_path)
                shutil.copytree(
                    pj(self.source_path, "include", "unicode"),
                    pj(self.buildEnv.install_dir, "include", "unicode"),
                )

            def _copy_bin(self, context):
                context.try_skip(self.build_path)
                shutil.copytree(
                    pj(self.source_path, "lib64"),
                    pj(self.buildEnv.install_dir, "lib"),
                    dirs_exist_ok=True,
                )

                def ignore_non_dll(path, names):
                    return [n for n in names if not n.endswith(".dll")]

                shutil.copytree(
                    pj(self.source_path, "bin64"),
                    pj(self.buildEnv.install_dir, "bin"),
                    ignore=ignore_non_dll,
                    dirs_exist_ok=True,
                )

            def _generate_pkg_config(self, context):
                context.try_skip(self.build_path)

                pkg_config_template = """ Copyright (C) 2016 and later: Unicode, Inc. and others.
# License & terms of use: http://www.unicode.org/copyright.html
# Copyright (C) 2010-2013, International Business Machines Corporation. All Rights Reserved.

# CFLAGS contains only anything end users should set
CFLAGS =
# CXXFLAGS contains only anything end users should set
CXXFLAGS =  -std=c++11
# DEFS only contains those UCONFIG_CPPFLAGS which are not auto-set by platform.h
DEFS =
prefix = {prefix}
exec_prefix = ${{prefix}}
libdir = ${{exec_prefix}}/lib
includedir = ${{prefix}}/include
baselibs = -lpthread -lm
UNICODE_VERSION={unicode_version}
ICUPREFIX=icu
ICULIBSUFFIX=
LIBICU=lib${{ICUPREFIX}}
pkglibdir=${{libdir}}/icu${{ICULIBSUFFIX}}/{version}
ICUDATA_NAME = icudt{major}l
ICUDESC=International Components for Unicode

Version: {version}
Cflags: -I${{includedir}}
Description: International Components for Unicode: {libdesc}
Name: {pkgname}
Libs: -L${{libdir}} {libs}"""

                pkg_config_dir = pj(self.buildEnv.install_dir, "lib", "pkgconfig")
                os.makedirs(pkg_config_dir, exist_ok=True)

                def writeFile(path, content):
                    with open(path, mode="w") as f:
                        f.write(content)

                writeFile(
                    pj(pkg_config_dir, "icu-i18n.pc"),
                    pkg_config_template.format(
                        prefix=self.buildEnv.install_dir,
                        version=ICU_VERSION,
                        major=ICU_MAJOR,
                        unicode_version=UNICODE_VERSION,
                        pkgname='icu-i18n',
                        libdesc='Internationalization library',
                        libs='-licuin -licuuc -licudt'
                    )
                )

                writeFile(
                    pj(pkg_config_dir, "icu-uc.pc"),
                    pkg_config_template.format(
                        prefix=self.buildEnv.install_dir,
                        version=ICU_VERSION,
                        major=ICU_MAJOR,
                        unicode_version=UNICODE_VERSION,
                        pkgname='icu-uc',
                        libdesc='Common and Data libraries',
                        libs='-licuuc -licudt'
                    )
                )
else:

    class Icu(Dependency):
        name = "icu4c"
        major = ICU_MAJOR

        class Source(ReleaseDownload):
            archive_src = Remotefile(
                f"icu4c-{ICU_VERSION}-sources.tgz",
                "06fa63ecb521048f8082f12ad988f6b678d90cbd88aafce24cbc94902b191d99",
                f"{ICU_RELEASE}/icu4c-{ICU_VERSION}-sources.tgz",
            )
            archive_data = Remotefile(
                f"icu4c-{ICU_VERSION}-data.zip",
                "b3a430009bb5fab77b1a4b98fab85cc8f887e26d4e4166121724298ae14d7224",
                f"{ICU_RELEASE}/icu4c-{ICU_VERSION}-data.zip",
            )

            archives = [archive_src, archive_data]

            def _extract(self, context):
                context.try_skip(self.extract_path)
                if os.path.exists(self.extract_path):
                    shutil.rmtree(self.extract_path)
                extract_archive(
                    pj(neutralEnv("archive_dir"), self.archive_src.name),
                    neutralEnv("source_dir"),
                    topdir=None,
                    name=self.source_dir,
                )
                shutil.rmtree(
                    pj(neutralEnv("source_dir"), self.source_dir, "source", "data")
                )
                extract_archive(
                    pj(neutralEnv("archive_dir"), self.archive_data.name),
                    pj(neutralEnv("source_dir"), self.source_dir, "source"),
                    topdir="data",
                    name="data",
                )

            patches = [
                "icu4c_fix_static_lib_name_mingw.patch",
                "icu4c_rpath.patch",
                "icu4c_wasm.patch",
            ]

        class Builder(MakeBuilder):
            subsource_dir = "source"
            make_install_targets = ["install"]

            @classmethod
            def get_dependencies(cls, configInfo, allDeps):
                plt = "native_static" if configInfo.static else "native_dyn"
                return [(plt, "icu4c")]

            @property
            def configure_options(self):
                yield "--disable-samples"
                yield "--disable-tests"
                yield "--disable-extras"
                yield "--disable-dyload"
                yield "--enable-rpath"
                yield "--disable-icuio"
                yield "--disable-layoutex"
                configInfo = self.buildEnv.configInfo
                if configInfo.build != "native":
                    icu_native_builder = get_target_step(
                        "icu4c", "native_static" if configInfo.static else "native_dyn"
                    )
                    yield f"--with-cross-build={icu_native_builder.build_path}"
                    yield "--disable-tools"
                if configInfo.build in ("android", "wasm"):
                    yield "--with-data-packaging=archive"

            def get_env(self, *, cross_comp_flags, cross_compilers, cross_path):
                env = super().get_env(
                                cross_comp_flags=cross_comp_flags,
                                cross_compilers=cross_compilers,
                                cross_path=cross_path,
                )
                if self.buildEnv.configInfo.build == "x86-64_musl":
                    del env["LD_LIBRARY_PATH"]
                return env

            def set_env(self, env):
                env["ICU_DATA_FILTER_FILE"] = pj(
                    os.path.dirname(os.path.realpath(__file__)),
                    "icu4c_data_filter.json",
                )

            def _post_configure_script(self, context):
                if self.buildEnv.configInfo.build != "wasm":
                    context.skip()
                context.try_skip(self.build_path)
                for line in fileinput.input(
                    pj(self.build_path, "Makefile"), inplace=True
                ):
                    if line == "#DATASUBDIR = data\n":
                        print("DATASUBDIR = data")
                    else:
                        print(line, end="")
