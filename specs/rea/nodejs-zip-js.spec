%global module %{nodejs_sitelib}/@zip.js/zip.js

Name:           nodejs-zip-js
Version:        2.25.1
Release:        %autorelease
Summary:        ZIP archive reader and writer for JavaScript
License:        BSD-3-Clause
URL:            https://github.com/gildas-lormeau/zip.js
Source0:        https://registry.npmjs.org/@zip.js/zip.js/-/zip.js-%{version}.tgz

BuildArch:      noarch
ExclusiveArch:  %{nodejs_arches} noarch
BuildRequires:  nodejs26-devel
BuildRequires:  jq
Requires:       nodejs(engine) >= 18
Provides:       npm(@zip.js/zip.js) = %{version}

%description
Read and write ZIP archives using the native JavaScript compression streams.

%prep
%autosetup -n package
rm -rf dist lib/core/streams/zlib-wasm lib/*wasm*.js lib/core/*wasm*.js

%build
jq '.main = "./index-native.cjs" | .module = "./index-native.js"
    | .exports = {".": {"import": .module, "require": .main}, "./package.json": "./package.json"}
    | del(.scripts, .devDependencies)' package.json > manifest
mv manifest package.json

%install
install -d %{buildroot}%{module}
cp -pr package.json index-native.js index-native.cjs index.d.*ts lib %{buildroot}%{module}/

%check
cd %{buildroot}%{module}
node-26 --input-type=module <<'EOF'
import assert from "node:assert/strict";
import { ZipReader, ZipWriter, Uint8ArrayReader, Uint8ArrayWriter, TextReader, TextWriter } from "@zip.js/zip.js";
const writer = new ZipWriter(new Uint8ArrayWriter());
await writer.add("test.txt", new TextReader("test"));
const reader = new ZipReader(new Uint8ArrayReader(await writer.close()));
const [entry] = await reader.getEntries();
assert.equal(await entry.getData(new TextWriter()), "test");
await reader.close();
EOF

%files
%license LICENSE
%doc README.md
%{nodejs_sitelib}/@zip.js/

%changelog
%autochangelog
