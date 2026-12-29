Name:           python-lzallright
Version:        0.3.0
Release:        %autorelease
Summary:        Python bindings for the Rust LZO compression library

License:        MIT
URL:            https://github.com/vlaci/lzallright
Source0:        %pypi_source lzallright

BuildRequires:  python3-devel
BuildRequires:  cargo-rpm-macros
BuildRequires:  python3-pytest

%global _description %{expand:
LZAllRight provides LZO compression and decompression of Python buffers.}

%description %{_description}

%package -n python3-lzallright
Summary:        %{summary}
# Includes the statically linked crates listed in LICENSE.dependencies.
License:        MIT AND (MIT OR Apache-2.0)

%description -n python3-lzallright %{_description}

%prep
%autosetup -n lzallright-%{version}
# Criterion is used for benchmarks only. Expose maturin's PyO3 features to cargo2rpm.
sed -i '/^criterion/d' {,python/,lzallright/}Cargo.toml
sed -i 's/^pyo3 = "0.29"/pyo3 = { version = "0.29", features = ["abi3-py311", "extension-module"] }/' python/Cargo.toml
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
%pyproject_save_files -l lzallright

%check
%pytest -q tests

%files -n python3-lzallright -f %{pyproject_files}
%license LICENSE.dependencies
%doc README.md

%changelog
%autochangelog
