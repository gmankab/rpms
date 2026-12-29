%bcond check 1
%global debug_package %{nil}
%global crate statrs

Name:           rust-statrs0.18
Version:        0.18.0
Release:        %autorelease
Summary:        Statistical computing library for Rust

License:        MIT
URL:            https://crates.io/crates/%{crate}
Source0:        %{crates_source}

BuildRequires:  cargo-rpm-macros >= 28

%global _description %{expand:
Source for the statrs crate, including the probability distributions used
by Unblob. Linear algebra and random number generation are optional.}

%description %{_description}

%package devel
Summary:        %{summary}
BuildArch:      noarch

%description devel %{_description}

%prep
%autosetup -n %{crate}-%{version}
# Criterion is used for benchmarks only.
sed -i '/^\[dev-dependencies.criterion\]/,+1d' Cargo.toml
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires

%build
%cargo_build

%install
%cargo_install_crate

%if %{with check}
%check
%cargo_test -- --lib
%endif

%files devel
%license %{crate_instdir}/LICENSE.md
%doc %{crate_instdir}/{CHANGELOG,README}.md
%dir %{crate_instdir}
%{crate_instdir}/{.cargo-checksum.json,Cargo.toml,src,tests}

%changelog
%autochangelog
