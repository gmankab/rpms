Name:           python-fs
Version:        2.4.16
Release:        %autorelease
Summary:        Common Python interface for filesystems

License:        MIT
URL:            https://github.com/PyFilesystem/pyfilesystem2
Source0:        %pypi_source fs

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest

%global _description %{expand:
PyFilesystem2 provides a common interface to local, in-memory, archive and
remote filesystems.}

%description %{_description}

%package -n python3-fs
Summary:        %{summary}

%description -n python3-fs %{_description}

%prep
%autosetup -n fs-%{version}
# Use the standard library for namespaces and entry points on modern Python.
sed -i '/^__import__("pkg_resources")/c__path__ = __import__("pkgutil").extend_path(__path__, __name__)' \
    fs/{,opener/}__init__.py
sed -i 's/^import pkg_resources$/from importlib.metadata import entry_points/
    s/pkg_resources.iter_entry_points("fs.opener")/entry_points(group="fs.opener")/
    s/pkg_resources.iter_entry_points("fs.opener", protocol)/iter(entry_points(group="fs.opener", name=protocol))/' \
    fs/opener/registry.py
sed -i '/^\s*setuptools\s*$/d' setup.cfg
# Python 3.12 removed the old unittest method alias.
sed -i 's/getattr(self, "assertRaisesRegex", self.assertRaisesRegexp)/self.assertRaisesRegex/' fs/test.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l fs

%check
%pytest -q tests/test_memoryfs.py
%{py3_test_envvars} %{python3} -c 'from fs import open_fs; assert open_fs("mem://").isempty("/")'

%files -n python3-fs -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
