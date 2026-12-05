Name:           l3c
Version:        1.0
Release:        1
Summary:        L3C project with shell launcher
License:        MIT
URL:            https://github.com/zgorov41-design/l3c
Source0:        l3c-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3, inxi

%description
L3C project with shell launcher, installed to /usr/bin and /opt/l3c.

%prep
%setup -q

%build

%install
mkdir -p %{buildroot}/usr/bin
mkdir -p %{buildroot}/opt/l3c
install -m755 l3c %{buildroot}/usr/bin/l3c
cp -a . %{buildroot}/opt/l3c/

%files
/usr/bin/l3c
/opt/l3c/

%changelog
* Sat Dec 05 2026 zgoro <zgorov41@gmail.com> - 1.0-1
- Initial package

