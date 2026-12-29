Name:           python-lzfse
Version:        0.4.2.post1
Release:        %autorelease
Summary:        Python bindings for the LZFSE compression library

License:        MIT
URL:            https://github.com/m1stadev/lzfse
Source0:        %pypi_source lzfse

BuildRequires:  python3-devel
BuildRequires:  gcc lzfse-devel

%global _description %{expand:
Python functions for compressing and decompressing buffers with LZFSE.}

%description %{_description}

%package -n python3-lzfse
Summary:        %{summary}

%description -n python3-lzfse %{_description}

%prep
%autosetup -n lzfse-%{version}
# Link the binding to Fedora's shared library.
rm -r lzfse
sed -i '/lzfse\/src/d' MANIFEST.in
sed -i 's/^packages = .*/packages = []/' pyproject.toml
sed -i "s/sources=lzfse_src/sources=['pylzfse.c']/; s/include_dirs=.*/libraries=['lzfse'],/" setup.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l lzfse

%check
%{py3_test_envvars} %{python3} -c 'import lzfse; data = b"Fedora" * 512; assert lzfse.decompress(lzfse.compress(data)) == data'

%files -n python3-lzfse -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
