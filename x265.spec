%global api_version 224

Summary:    H.265/HEVC encoder
Name:       x265
Version:    4.4
Release:    2%{?dist}
Epoch:      1
URL:        http://x265.org/
# source/dynamicHDR10/json11 - MIT
# source/common/x86/x86inc.asm - ISC
# everything else - GPL-2.0-or-later
License:    GPL-2.0-or-later AND MIT AND ISC

Source0:    https://github.com/Multicorewareinc/%{name}/archive/%{version}.tar.gz#/%{name}-%{version}.tar.gz
Patch0:     %{name}-high-bit-depth-soname.patch
Patch1:     %{name}-fix-aarch64-build.patch
# https://github.com/HandBrake/HandBrake/tree/d565485a636f021ae0807b0fa9ad765feac35bd3
Patch2:     %{name}-HandBrake.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
%ifnarch %{ix86}
BuildRequires:  nasm >= 2.13
%endif
BuildRequires:  numactl-devel

%description
The primary objective of x265 is to become the best H.265/HEVC encoder
available anywhere, offering the highest compression efficiency and the highest
performance on a wide variety of hardware platforms.

This package contains the command line encoder.

%package libs
Summary:    H.265/HEVC encoder library

%description libs
The primary objective of x265 is to become the best H.265/HEVC encoder
available anywhere, offering the highest compression efficiency and the
highest performance on a wide variety of hardware platforms.

This package contains the shared library.

%package devel
Summary:    H.265/HEVC encoder library development files
Requires:   %{name}-libs%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description devel
The primary objective of x265 is to become the best H.265/HEVC encoder
available anywhere, offering the highest compression efficiency and the highest
performance on a wide variety of hardware platforms.

This package contains the shared library development files.

%prep
%autosetup -p1

%build
# High depth libraries (from source/h265.h):
#   If the requested bitDepth is not supported by the linked libx265, it will
#   attempt to dynamically bind from a shared library with an appropriate name:
#     8bit:  libx265_main.so
#     10bit: libx265_main10.so
#     12bit: libx265_main12.so
#
# Trying to link 10/12 bits statically inside the shared library (as per
# https://aur.archlinux.org/cgit/aur.git/tree/PKGBUILD?h=x265-hg#n45) makes the
# library not strippable.

# Setting GIT_ARCHETYPE to 1 is like using git as a build dependency:
build() {
%cmake -G "Unix Makefiles" \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DCMAKE_SKIP_RPATH=ON \
  -DENABLE_ALPHA=ON \
  -DENABLE_HDR10_PLUS=ON \
  -DENABLE_MULTIVIEW=ON \
  -DENABLE_PIC=ON \
  -DENABLE_SCC_EXT=ON \
  -DENABLE_SHARED=ON \
  -DENABLE_TESTS=ON \
  -DGIT_ARCHETYPE="1" \
  -DLIB_INSTALL_DIR:STRING=%{_lib} \
%ifarch %{ix86}
  -DENABLE_ASSEMBLY=OFF \
%endif
  $* \
  ../source
%cmake_build
}

%ifnarch %{ix86}
# 10/12 bit libraries are supported only on 64 bit
mkdir 12bit; pushd 12bit
  build \
    -DENABLE_CLI=OFF \
    -DHIGH_BIT_DEPTH=ON \
    -DMAIN12=ON
popd

mkdir 10bit; pushd 10bit
  build \
    -DENABLE_CLI=OFF \
    -DHIGH_BIT_DEPTH=ON
popd
%endif

# 8 bit + dynamicHDR CLI
mkdir 8bit; pushd 8bit
  build \
    -DENABLE_CLI=ON
popd

%install
for i in 8 10 12; do
  if [ -d ${i}bit ]; then
    pushd ${i}bit
      %cmake_install
      rm -f %{buildroot}%{_libdir}/libx265_main${i}.so
    popd
  fi
done

find %{buildroot} -name "*.a" -delete

%check
# TestBench requires assembly, which is disabled on i686
%ifnarch %{ix86}
for i in 8 10 12; do
  if [ -d ${i}bit ]; then
    ${i}bit/%{__cmake_builddir}/test/TestBench --nobench
  fi
done
%endif

%files
%{_bindir}/%{name}

%files libs
%license COPYING
%{_libdir}/libhdr10plus.so
%{_libdir}/lib%{name}.so.%{api_version}
%ifnarch %{ix86}
%{_libdir}/lib%{name}_main10.so.%{api_version}
%{_libdir}/lib%{name}_main12.so.%{api_version}
%endif

%files devel
%doc doc/*
%{_includedir}/hdr10plus.h
%{_includedir}/%{name}.h
%{_includedir}/%{name}_config.h
%{_libdir}/lib%{name}.so
%{_libdir}/pkgconfig/%{name}.pc

%changelog
* Tue Dec 29 2026 Simone Caronni <negativo17@gmail.com> - 1:4.4-2
- Disable VMAF. It only measures quality and has no influence on the encoding,
  the output is identical without it. The score is calculated for every frame
  but is ignored by FFmpeg and HandBrake, encoding up to 45% slower for nothing.
  It also makes the x265 command refuse to encode without --recon. The libvmaf
  filter in FFmpeg can be used to measure quality.
- Clean up SPEC file.

* Tue Dec 29 2026 Simone Caronni <negativo17@gmail.com> - 1:4.4-1
- Update to 4.4.
- Update HandBrake patches to 1.12.0.
- Drop upstreamed GCC 15 patch.

* Mon Oct 05 2026 Simone Caronni <negativo17@gmail.com> - 1:4.3-2
- Fix check section and run tests for all bit depths.
- Look for VMAF models in /usr/share/model and suggest vmaf-models.

* Fri Sep 11 2026 Simone Caronni <negativo17@gmail.com> - 1:4.3-1
- Update to 4.3.
- Update tarball URL.

* Fri May 22 2026 Simone Caronni <negativo17@gmail.com> - 1:4.2-1
- Update to 4.2.
- Update HandBrake patches.
- Trim changelog.

* Wed Feb 11 2026 Simone Caronni <negativo17@gmail.com> - 1:4.1-6
- Fix build on Fedora 44+.

* Mon Nov 03 2025 Simone Caronni <negativo17@gmail.com> - 1:4.1-5
- Fix build on i686.
- Add check section.

* Tue Sep 09 2025 Simone Caronni <negativo17@gmail.com> - 1:4.1-4
- Update HandBrake patches to 1.10.2.

* Sat Mar 15 2025 Simone Caronni <negativo17@gmail.com> - 1:4.1-3
- Fix build on Fedora 42.

* Tue Dec 03 2024 Simone Caronni <negativo17@gmail.com> - 1:4.1-2
- Update patches, drop SVT-HEVC support.

* Tue Dec 03 2024 Simone Caronni <negativo17@gmail.com> - 1:4.1-1
- Update to 4.1.

* Mon Sep 30 2024 Simone Caronni <negativo17@gmail.com> - 1:4.0-1
- Update to 4.0.
- Trim changelog.
- Drop snapshot build support.

* Fri Apr 12 2024 Simone Caronni <negativo17@gmail.com> - 1:3.6-10
- Update to 3.6 final.

* Wed Jan 10 2024 Simone Caronni <negativo17@gmail.com> - 1:3.6-9.20231213gitce8642f22123
- Update to latest snapshot.
