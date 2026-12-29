Name:           python-plotext
Version:        5.3.2
Release:        %autorelease
Summary:        Draw plots in a terminal with Python

License:        MIT
URL:            https://github.com/piccolomo/plotext
Source0:        %pypi_source plotext

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  help2man

%global _description %{expand:
Plotext renders plots, histograms and charts as text in a terminal.}

%description %{_description}

%package -n python3-plotext
Summary:        %{summary}

%description -n python3-plotext %{_description}

%prep
%autosetup -n plotext-%{version}
chmod -x LICENSE README.md plotext/*.py
sed -i '1{/^#!/d;}' plotext/plotext_cli.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l plotext
install -d %{buildroot}%{_mandir}/man1
%{py3_test_envvars} help2man -N -n "%{summary}" --version-string="plotext %{version}" \
    -o %{buildroot}%{_mandir}/man1/plotext.1 %{buildroot}%{_bindir}/plotext

%check
%{py3_test_envvars} %{python3} -c 'import plotext as p; p.plot([1, 2]); assert p.build()'

%files -n python3-plotext -f %{pyproject_files}
%doc README.md
%{_bindir}/plotext
%{_mandir}/man1/plotext.1*

%changelog
%autochangelog
