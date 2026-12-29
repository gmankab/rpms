# Header-only library. Run the compile test on every target architecture.
%global debug_package %{nil}

Name:           nodejs-node-addon-api
Version:        7.1.0
Release:        %autorelease
Summary:        C++ wrappers for the Node-API
License:        MIT
URL:            https://github.com/nodejs/node-addon-api
Source0:        https://registry.npmjs.org/node-addon-api/-/node-addon-api-%{version}.tgz

ExclusiveArch:  %{nodejs_arches}
BuildRequires:  gcc-c++
BuildRequires:  nodejs26-devel
BuildRequires:  pkgconf-pkg-config

%description
Header-only C++ interface for building native Node.js modules.

%package devel
Summary:        %{summary}
BuildArch:      noarch
Requires:       pkgconfig(nodejs-26)
Provides:       %{name}-static = %{version}-%{release}

%description devel
Headers for building native Node.js modules with the C++ Node-API wrappers.

%prep
%autosetup -n package

%build
# Header-only library.

%install
install -Dpm0644 -t %{buildroot}%{_includedir}/node-addon-api napi*.h

%check
echo '#include <napi.h>' | %{__cxx} -x c++ -fsyntax-only \
    -I%{buildroot}%{_includedir}/node-addon-api $(pkg-config --cflags nodejs-26) -

%files devel
%license LICENSE.md
%doc README.md
%{_includedir}/node-addon-api/

%changelog
%autochangelog
