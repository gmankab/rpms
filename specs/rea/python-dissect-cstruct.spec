Name:           python-dissect-cstruct
Version:        4.7
Release:        %autorelease
Summary:        Python parser for C-style data structures

License:        Apache-2.0
URL:            https://github.com/fox-it/dissect.cstruct
Source0:        %pypi_source dissect_cstruct
Patch0:         dissect-cstruct-scanner.patch

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  help2man
BuildRequires:  python3-pytest

%global _description %{expand:
Dissect cstruct reads and writes binary data using C-like structure
definitions, including bit fields, arrays and unions.}

%description %{_description}

%package -n python3-dissect-cstruct
Summary:        %{summary}

%description -n python3-dissect-cstruct %{_description}

%prep
%autosetup -n dissect_cstruct-%{version} -p1

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l dissect
install -d %{buildroot}%{_mandir}/man1
%{py3_test_envvars} help2man -N -n "Generate Python stubs for C structures" \
    --version-string="cstruct-stubgen %{version}" -o %{buildroot}%{_mandir}/man1/cstruct-stubgen.1 \
    %{buildroot}%{_bindir}/cstruct-stubgen

%check
%pytest -q

%files -n python3-dissect-cstruct -f %{pyproject_files}
%license COPYRIGHT
%doc README.md
%{_bindir}/cstruct-stubgen
%{_mandir}/man1/cstruct-stubgen.1*

%changelog
%autochangelog
