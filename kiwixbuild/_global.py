import argparse
from collections import OrderedDict as _OrderedDict
import platform
from .versions import release_versions

_neutralEnv = None
_options = None
_target_steps = _OrderedDict()
_project_versions = _OrderedDict()


def set_neutralEnv(env):
    global _neutralEnv
    _neutralEnv = env


def neutralEnv(what):
    return getattr(_neutralEnv, what)


def set_options(options):
    global _options
    _options = options


def option(what):
    return getattr(_options, what)


def add_target_step(key, what):
    _target_steps[key] = what


def get_target_step(key, default_context=None):
    if isinstance(key, tuple):
        context, target = key
    else:
        context, target = default_context, key
    return _target_steps[(context, target)]


def target_steps():
    return _target_steps


def get_project_ref(project: str) -> str | None:
    try:
        return option(f"ref_{project.replace('-', '_')}")
    except AttributeError:
        return None

def set_project_ref(project: str, version: str):
    if _options is None:  # outside kiwix-build, cli is not used
        set_options(argparse.Namespace())
    setattr(_options, f"ref_{project.replace('-', '_')}", version)

def set_project_version(project, version):
    _project_versions[project] = version

def get_project_version(project) -> str | None:
    return _project_versions.get(project)

def project_versions() -> dict[str, str]:
    return _project_versions

def project_refs() -> dict[str, str]:
    return {
        project: get_project_ref(project) # type: ignore
        for project in release_versions
        if get_project_ref(project)
    } 
