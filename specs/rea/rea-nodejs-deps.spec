%global module %{nodejs_sitelib}/rea

Name:           rea-nodejs-deps
Version:        7.2.0
Release:        %autorelease
Summary:        Private JavaScript dependencies for REA
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT AND Zlib
URL:            https://github.com/morluto/rea
Source0:        https://registry.npmjs.org/rea-agents/-/rea-agents-%{version}.tgz

BuildArch:      noarch
ExclusiveArch:  %{nodejs_arches} noarch
BuildRequires:  jq
BuildRequires:  nodejs26-devel
BuildRequires:  nodejs-lydell-node-pty = 1.1.0
BuildRequires:  nodejs-openpgp = 6.3.3
BuildRequires:  nodejs-playwright-core = 1.65.2
BuildRequires:  nodejs-zip-js = 2.25.1
Requires:       nodejs-lydell-node-pty = 1.1.0
Requires:       nodejs-openpgp = 6.3.3
Requires:       nodejs-playwright-core = 1.65.2
Requires:       nodejs-zip-js = 2.25.1

%description
The locked JavaScript dependency tree for REA. The terminal binding,
OpenPGP, Playwright and ZIP libraries are provided by separate RPMs.

%prep
%setup -q -T -c
tar -xf %{SOURCE0} --strip-components=1 package/{node_modules,package.json,licenses}
# Remove all platform binaries and modules supplied by the RPMs above.
rm -rf node_modules/{@napi-rs,evmole,@lydell,@zip.js,openpgp,eckey-utils,playwright-core}
find node_modules \( -name '.*' -o -name test -o -name tests -o -name bin \) \
    -prune -exec rm -r {} +
find node_modules -type f \( -name '*.map' -o -name '*.tsbuildinfo' -o -name '*.d.*ts' \
    -o -name '*.sh' -o -name 'bin.*js' -o -name 'cli.*js' \) -delete
find node_modules -type f -perm /111 -exec chmod a-x {} +

%build
# A private manifest lets Fedora's Node.js generator inventory bundled modules.
jq '{name: "%{name}", version, private: true,
     dependencies: (.dependencies | del(.["@napi-rs/lzma"], .evmole))}' package.json > runtime.json

%install
install -Dpm0644 runtime.json %{buildroot}%{module}/package.json
cp -pr node_modules %{buildroot}%{module}/

%check
cd %{buildroot}%{module}
node-26 -e 'const assert = require("node:assert/strict");
    for (const [name, version] of Object.entries(require("./package.json").dependencies)) {
        const root = require("node:fs").existsSync("node_modules/" + name) ? "./node_modules/" : "%{nodejs_sitelib}/";
        assert.equal(require(root + name + "/package.json").version, version, name);
    }'

%files
%doc licenses/README.md
%license licenses/npm-*.txt licenses/protobuf-es-*-LICENSE.txt
%license licenses/cfworker-MIT.txt licenses/xterm-MIT.txt licenses/Apache-2.0.txt
%{module}/

%changelog
%autochangelog
