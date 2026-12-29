Name:           python-pyperscan
Version:        0.4.0
Release:        %autorelease
Summary:        Python interface to the Vectorscan pattern matching library

License:        MIT OR Apache-2.0
URL:            https://github.com/vlaci/pyperscan
Source0:        %pypi_source pyperscan

BuildRequires:  python3-devel
BuildRequires:  cargo-rpm-macros
BuildRequires:  python3-pytest
BuildRequires:  clang-devel pkgconfig(libhs)

%global _description %{expand:
Pyperscan lets Python applications search streams and buffers for multiple
patterns using Fedora's Vectorscan library.}

%description %{_description}

%package -n python3-pyperscan
Summary:        %{summary}

%description -n python3-pyperscan %{_description}

%prep
%autosetup -n pyperscan-%{version}
# Install the changelog as documentation instead of at the root of site-packages.
sed -i '/^include = .*CHANGELOG/d' pyproject.toml
# The wrapper uses the same bindgen API in Fedora's 0.72 release.
sed -i 's/^bindgen = "0.73.2"/bindgen = "0.72.1"/' hyperscan-sys/Cargo.toml
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -a
%pyproject_buildrequires

%build
export MATURIN_PEP517_ARGS="--profile rpm"
%pyproject_wheel
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%pyproject_install
%pyproject_save_files -l pyperscan

%check
%pytest -q tests

%files -n python3-pyperscan -f %{pyproject_files}
%license LICENSE.dependencies
%doc README.md CHANGELOG.md

%changelog
%autochangelog
