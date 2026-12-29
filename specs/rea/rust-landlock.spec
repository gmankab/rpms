%bcond check 1
%global debug_package %{nil}
%global crate landlock

Name:           rust-landlock
Version:        0.4.7
Release:        %autorelease
Summary:        Rust interface to the Linux Landlock security module

License:        MIT OR Apache-2.0
URL:            https://crates.io/crates/%{crate}
Source0:        %{crates_source}

BuildRequires:  cargo-rpm-macros >= 28

%global _description %{expand:
Rust source for constructing Landlock rules and applying them to a process.}

%description %{_description}

%package devel
Summary:        %{summary}
BuildArch:      noarch

%description devel %{_description}

%prep
%autosetup -n %{crate}-%{version}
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
%license %{crate_instdir}/{COPYRIGHT,LICENSE-APACHE,LICENSE-MIT}
%doc %{crate_instdir}/{CHANGELOG,CONTRIBUTING,README}.md
%dir %{crate_instdir}
%{crate_instdir}/{.cargo-checksum.json,Cargo.toml,examples,src}

%changelog
%autochangelog
