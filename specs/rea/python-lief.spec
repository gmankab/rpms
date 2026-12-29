Name:           python-lief
Version:        0.17.6
Release:        %autorelease
Summary:        Python bindings for the LIEF executable format library

License:        Apache-2.0
URL:            https://github.com/lief-project/LIEF
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/LIEF-%{version}.tar.gz

BuildRequires:  python3-devel python3-nanobind
BuildRequires:  cmake gcc-c++ ninja-build
BuildRequires:  lief-devel = %{version}
BuildRequires:  expected-devel fmt-devel span-devel spdlog-devel robin-map-devel

%global _description %{expand:
Python bindings to read and write executables with the system LIEF library.}

%description %{_description}

%package -n python3-lief
Summary:        %{summary}
# The extension links the nanobind runtime statically.
License:        Apache-2.0 AND BSD-3-Clause
Requires:       lief%{?_isa} = %{version}

%description -n python3-lief %{_description}

%prep
%autosetup -n LIEF-%{version}
# Use the upstream scikit-build backend directly with Fedora's libraries.
sed -e 's/^requires = .*/requires = ["scikit-build-core"]/' \
    -e 's/^build-backend = .*/build-backend = "scikit_build_core.build"/' \
    -e '/^backend-path/d; /^metadata\./d' \
    -e 's/^dynamic = .*/version = "%{version}"/' \
    -e '/^\[tool.scikit-build\]/a wheel.packages = ["api/python/lief"]\nbuild.targets = ["pyLIEF"]' \
    api/python/pyproject.toml > pyproject.toml
cp %{python3_sitelib}/nanobind-*.dist-info/licenses/LICENSE LICENSE.nanobind
# Preserve debug information for RPM.
sed -i '/^  NOMINSIZE/a\  NOSTRIP' api/python/CMakeLists.txt

# nanobind now defines memoryview. Keep LIEF's extended C++ class distinct.
sed -i -E 's/\bmemoryview\b/lief_memoryview/g; s/"lief_memoryview"/"memoryview"/g' api/python/src/nanobind/extra/memoryview.hpp
find api/python/src -type f \( -name '*.cpp' -o -name '*.hpp' \) -exec sed -i 's/::memoryview\b/::lief_memoryview/g' {} +

%generate_buildrequires
%pyproject_buildrequires -R

%build
%limit_build -m 1600
export SKBUILD_INSTALL_STRIP=false
export CMAKE_BUILD_PARALLEL_LEVEL=%{_smp_build_ncpus}
export CMAKE_ARGS="-DLIEF_PYTHON_API=ON -DLIEF_PY_LIEF_EXT=ON -DLIEF_PY_LIEF_EXT_SHARED=ON \
    -DLIEF_OPT_NANOBIND_EXTERNAL=ON -Dnanobind_DIR=$(%{python3} -m nanobind --cmake_dir) \
    -DLIEF_EXTERNAL_SPDLOG=ON -DLIEF_OPT_EXTERNAL_EXPECTED=ON -DLIEF_OPT_EXTERNAL_SPAN=ON \
    -DLIEF_C_API=OFF -DLIEF_INSTALL=OFF -DLIEF_EXAMPLES=OFF"
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -L lief

%check
%{py3_test_envvars} %{python3} -c 'import lief; assert lief.__version__.startswith("%{version}")'

%files -n python3-lief -f %{pyproject_files}
%license LICENSE LICENSE.nanobind
%doc README.md

%changelog
%autochangelog
