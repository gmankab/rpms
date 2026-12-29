Name:           python-structlog
Version:        26.1.0
Release:        %autorelease
Summary:        Structured logging for Python

License:        MIT OR Apache-2.0
URL:            https://www.structlog.org/
Source0:        %pypi_source structlog

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  python3-pytest python3-pytest-asyncio

%global _description %{expand:
Structlog adds structured events, context and processors to Python logging.}

%description %{_description}

%package -n python3-structlog
Summary:        %{summary}

%description -n python3-structlog %{_description}

%prep
%autosetup -n structlog-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l structlog

%check
%pytest -q tests/test_{base,config,testing,utils}.py

%files -n python3-structlog -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
