Name:           nodejs-playwright-core
Version:        1.65.2
Release:        %autorelease
Summary:        Browser automation library for Node.js
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND BlueOak-1.0.0 AND ISC AND MIT
URL:            https://github.com/microsoft/playwright
Source0:        https://registry.npmjs.org/playwright-core/-/playwright-core-%{version}.tgz

BuildArch:      noarch
ExclusiveArch:  %{nodejs_arches} noarch
BuildRequires:  nodejs26-devel
BuildRequires:  jq

# Upstream lists the modules compiled into each JavaScript bundle in its license file.
%global _local_file_attrs playwright
%global __playwright_path /playwright-core/lib/.*[.]js[.]LICENSE$
%define __playwright_provides() %(sed -nE 's/^- ([^ ]+)@([0-9][^ ]*) .*/bundled(nodejs-\\1) = \\2/p' '%{1}')

%description
The Playwright API for controlling separately installed browsers. This
package excludes the bundled browser installer, UI and WebP codec.

%prep
%autosetup -n package
rm -rf lib/vite lib/webp_codec.* lib/xdg-open bin

%build
jq 'del(.bin)' package.json > manifest
mv manifest package.json

%install
install -d %{buildroot}%{nodejs_sitelib}/playwright-core
cp -pr package.json index.* browsers.json lib types %{buildroot}%{nodejs_sitelib}/playwright-core/

%check
cd %{buildroot}%{nodejs_sitelib}/playwright-core
node-26 -e 'require("node:assert/strict").equal(typeof require("./").chromium.launch, "function")'

%files
%license LICENSE NOTICE ThirdPartyNotices.txt
%doc README.md
%{nodejs_sitelib}/playwright-core/

%changelog
%autochangelog
