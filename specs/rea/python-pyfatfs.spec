Name:           python-pyfatfs
Version:        1.1.0
Release:        %autorelease
Summary:        Python support for FAT12, FAT16 and FAT32 filesystems

License:        MIT
URL:            https://github.com/nathanhi/pyfatfs
Source0:        %pypi_source pyfatfs

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest
BuildRequires:  python3-pytest-mock

%global _description %{expand:
PyFatFS provides a FAT filesystem implementation and a PyFilesystem2 adapter.}

%description %{_description}

%package -n python3-pyfatfs
Summary:        %{summary}

%description -n python3-pyfatfs %{_description}

%prep
%autosetup -n pyfatfs-%{version}
sed -i '1{/^#!/d;}' pyfatfs/*.py
# Use Fedora's maintained versions of the build tools.
sed -i 's/setuptools ~= 67.8/setuptools/; s/setuptools_scm\[toml\] ~= 7.1/setuptools_scm/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l pyfatfs

%check
%pytest -q tests

%files -n python3-pyfatfs -f %{pyproject_files}
%doc README.rst

%changelog
%autochangelog
