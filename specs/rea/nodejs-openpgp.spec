Name:           nodejs-openpgp
Version:        6.3.3
Release:        %autorelease
Summary:        Lightweight OpenPGP module for JavaScript
License:        LGPL-3.0-or-later AND MIT
URL:            https://github.com/openpgpjs/openpgpjs
Source0:        https://registry.npmjs.org/openpgp/-/openpgp-%{version}.tgz
Source1:        %{url}/archive/refs/tags/v%{version}.tar.gz#/openpgpjs-%{version}.tar.gz

BuildArch:      noarch
ExclusiveArch:  %{nodejs_arches} noarch
BuildRequires:  nodejs26-devel
BuildRequires:  jq

%description
Lightweight OpenPGP implementation for JavaScript, used by REA to verify
detached signatures. This build excludes the binary Argon2 module.

%prep
%autosetup -n package
# The lightweight ESM entry point is self-contained. Only the Node-specific
# build needs eckey-utils. Keep the original sources in the source RPM.
rm -rf dist/node dist/openpgp.* dist/lightweight/argon2id* dist/lightweight/*.min.*

%build
jq '.main = "./dist/lightweight/openpgp.mjs"
    | .exports = {".": .main, "./lightweight": .main, "./package.json": "./package.json"}
    | del(.module, .browser, .scripts, .devDependencies, .dependencies)' package.json > manifest
mv manifest package.json

%install
install -d %{buildroot}%{nodejs_sitelib}/openpgp
cp -pr package.json dist %{buildroot}%{nodejs_sitelib}/openpgp/

%check
cd %{buildroot}%{nodejs_sitelib}/openpgp
node-26 --input-type=module -e 'import { verify } from "openpgp";
    if (typeof verify !== "function") process.exit(1)'

%files
%license LICENSE
%doc README.md
%{nodejs_sitelib}/openpgp/

%changelog
%autochangelog
