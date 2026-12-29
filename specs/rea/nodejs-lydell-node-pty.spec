%global commit 0407346d07b22729198c26d564011d96fca33297
%global module %{nodejs_sitearch}/@lydell/node-pty

Name:           nodejs-lydell-node-pty
Version:        1.1.0
Release:        %autorelease
Summary:        Pseudo-terminal bindings for Node.js
License:        MIT
URL:            https://github.com/lydell/node-pty
# The npm package contains the JavaScript interface. Compile the native
# binding from the same release's Git commit instead of using a binary npm.
Source0:        %{url}/archive/%{commit}.tar.gz#/node-pty-%{commit}.tar.gz
Source1:        https://registry.npmjs.org/@lydell/node-pty/-/node-pty-%{version}.tgz
Patch0:         node-pty-clear-groups.patch

ExclusiveArch:  %{nodejs_arches}
BuildRequires:  gcc-c++
BuildRequires:  nodejs26-devel
BuildRequires:  nodejs-node-addon-api-static = 7.1.0
BuildRequires:  pkgconf-pkg-config
Requires:       nodejs26
Provides:       npm(@lydell/node-pty) = %{version}
%{?nodejs_default_filter}

%description
Create and control terminal sessions from Node.js using the Linux PTY API.

%prep
%autosetup -n node-pty-%{commit} -a 1 -p1

%build
%{__cxx} %{build_cxxflags} -fPIC -shared -pthread -DNODE_GYP_MODULE_NAME=pty \
    -I%{_includedir}/node-addon-api $(pkg-config --cflags nodejs-26) \
    src/unix/pty.cc %{build_ldflags} -lutil -o pty.node

%install
install -d %{buildroot}%{module}
cp -pr package/{package.json,*.js,*.d.ts,shared,worker} %{buildroot}%{module}/
arch=$(node-26 -p process.arch)
install -Dpm0755 pty.node %{buildroot}%{module}/node_modules/@lydell/node-pty-linux-$arch/pty.node

%check
cd %{buildroot}%{module}
node-26 -e 'const term = require("./").spawn("/usr/bin/true", []);
    term.onExit(({exitCode}) => process.exit(exitCode))'

%files
%license LICENSE
%doc package/README.md
%{nodejs_sitearch}/@lydell/

%changelog
%autochangelog
