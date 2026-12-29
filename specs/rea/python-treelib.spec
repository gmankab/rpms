Name:           python-treelib
Version:        1.8.0
Release:        %autorelease
Summary:        Tree data structures for Python

License:        Apache-2.0
URL:            https://github.com/caesar0301/treelib
Source0:        %pypi_source treelib

BuildArch:      noarch
BuildRequires:  python3-devel

%global _description %{expand:
Treelib provides Python classes for creating, traversing and displaying trees.}

%description %{_description}

%package -n python3-treelib
Summary:        %{summary}

%description -n python3-treelib %{_description}

%prep
%autosetup -n treelib-%{version}
sed -i '1{/^#!/d;}' treelib/*.py

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l treelib

%check
%{py3_test_envvars} %{python3} -c 'from treelib import Tree; t = Tree(); t.create_node("root"); assert t.size() == 1'

%files -n python3-treelib -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
