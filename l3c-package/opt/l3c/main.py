import re
import subprocess
import os
import json

cpu_driver = None
gpu_driver = None
bluetooth = None
intel_graphics = None
mode = None
building = False

base = """CONFIG_64BIT=y
CONFIG_MODULES=y
CONFIG_EXPERT=y
CONFIG_PRINTK=y
CONFIG_BINFMT_ELF=y
CONFIG_BINFMT_SCRIPT=y
CONFIG_PROC_FS=y
CONFIG_SYSFS=y
CONFIG_TMPFS=y
CONFIG_DEVTMPFS=y
CONFIG_DEVTMPFS_MOUNT=y
CONFIG_UNIX=y
CONFIG_INOTIFY_USER=y
CONFIG_BLK_DEV=y
CONFIG_BLOCK=y
CONFIG_MULTIUSER=y
CONFIG_FUTEX=y
CONFIG_EPOLL=y
CONFIG_POSIX_TIMERS=y
CONFIG_SHMEM=y
CONFIG_AIO=y
CONFIG_ADVISE_SYSCALLS=y
CONFIG_SIGNALFD=y
CONFIG_TIMERFD=y
CONFIG_EVENTFD=y
CONFIG_PROC_SYSCTL=y
CONFIG_TTY=y
CONFIG_UNIX98_PTYS=y
CONFIG_EXT4_FS=y
CONFIG_ISO9660_FS=y
CONFIG_VFAT_FS=y
CONFIG_FW_LOADER=y
CONFIG_PCI=y
CONFIG_ATA=y
CONFIG_SATA_AHCI=y
CONFIG_NVME_CORE=y
CONFIG_BLK_DEV_NVME=y
CONFIG_SCSI=y
CONFIG_BLK_DEV_SD=y
CONFIG_USB=y
CONFIG_USB_XHCI_HCD=y
CONFIG_USB_EHCI_HCD=y
CONFIG_USB_STORAGE=y
CONFIG_HID=y
CONFIG_HID_GENERIC=y
CONFIG_USB_HID=y
CONFIG_INPUT=y
CONFIG_INPUT_KEYBOARD=y
CONFIG_INPUT_MOUSE=y
CONFIG_NET=y
CONFIG_PACKET=y
CONFIG_INET=y
CONFIG_IPV6=y""".splitlines()

packages = ["build-essential", "flex", "bison", "libssl-dev","libelf-dev", "dwarves", "bc", "cpio", "python3","libncurses-dev", "fakeroot", "git"]
v = -1
v74rc4 = "https://cdn.kernel.org/pub/linux/kernel/v7.x/testing/linux-7.4-rc4.tar.xz"

cmd = ["apt", "install", "-y"] + packages

check = subprocess.run(["inxi", "--version"], capture_output=True, text=True)
if "License" in check.stdout:
    install = True   
    subprocess.run("inxi -Fxz > hardware-report.txt",shell=True,capture_output=False,text=True)
else:
    install = False 

def parse_inxi(filename):
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()

    sections = {}
    current = "_header"
    sections[current] = []
    for line in content.splitlines():
        m = re.match(r"^([A-Z][A-Za-z ]+):\s*$", line)
        if m:
            current = m.group(1).strip()
            sections[current] = []
        else:
            sections[current].append(line)

    joined = {k: " ".join(v).strip() for k, v in sections.items()}

    def grab(section, pattern, group=1):
        if section not in joined:
            return None
        m = re.search(pattern, joined[section])
        return m.group(group).strip() if m else None

    data = {
        "kernel":    grab("System", r"Kernel:\s+(\S+)"),
        "distro":    grab("System", r"Distro:\s+(.+)"),
        "compiler":  grab("System", r"compiler:\s+gcc\s+v:\s+(\S+)"),

        "cpu_model": grab("CPU", r"model:\s+(.+?)\s+bits:"),
        "cpu_arch":  grab("CPU", r"arch:\s+(\S+)"),
        "cpu_cache": grab("CPU", r"cache:\s+(.+?)\s*(?:Speed|$)"),
        "cpu_speed": grab("CPU", r"Speed $MHz$: avg:\s+(\d+)"),
        "cpu_flags": grab("CPU", r"Flags:\s+(.+)"),

        "gpu_device":  grab("Graphics", r"Device-1:.*?driver:\s+(\S+)"),
        "gpu_driver":  grab("Graphics", r"driver:\s+(\S+)"),
        "renderer":    grab("Graphics", r"renderer:\s+(.+)"),
        "opengl":      grab("Graphics", r"API: OpenGL v:\s+(\S+)"),
        "display_res": grab("Graphics", r"resolution:\s+(\S+)"),
        "display_srv": grab("Graphics", r"server:\s+(\S+)"),

        "ram_total":     grab("Info", r"Memory: total:\s+(\S+)"),
        "ram_available": grab("Info", r"available:\s+(\S+)"),
        "ram_used":      grab("Info", r"used:\s+(\S+ $\S+%$)"),
        "swap":          grab("Swap", r"size:\s+(\S+)"),

        "storage_total": grab("Drives", r"total:\s+(\S+)"),
        "storage_used":  grab("Drives", r"used:\s+(\S+ $\S+%$)"),
        "drives": re.findall(
            r"(ID-\d+:\s+/dev/\S+\s+model:\s+\S+\s+size:\s+\S+)",
            joined.get("Drives", "")),

        "audio_status": grab("Audio", r"Message:\s+(.+)"),
        "audio_server": grab("Audio", r"(Server-\d+:\s+\S+\s+v:\s+\S+)"),

        "net_iface":  grab("Network", r"IF-ID-1:\s+(\S+)"),
        "net_state":  grab("Network", r"state:\s+(\w+)"),
        "net_speed":  grab("Network", r"speed:\s+(\S+)"),
    }
    return {k: v for k, v in data.items() if v}
if check:
    if __name__ == "__main__":
        info = parse_inxi("hardware-report.txt")
        #for k, v in info.items():
            #print(f"{k:>15}: {v}")
subprocess.run("lsmod > ~/lsmod-now.txt", shell=True, check=True)


info = parse_inxi("hardware-report.txt")


cpu_name = info.get("cpu_model")        
gpu_name = info.get("gpu_driver")       
#print (f"cpu:{cpu_name} gpu:{gpu_name}")

if "Intel" in cpu_name:
    ask_intel = True
    cpu_driver = """CONFIG_SMP=y
CONFIG_MICROCODE=y
CONFIG_MICROCODE_INTEL=y
CONFIG_CPU_FREQ=y
CONFIG_X86_INTEL_PSTATE=y
CONFIG_INTEL_IDLE=y
CONFIG_THERMAL=y
CONFIG_X86_MCE=y
CONFIG_X86_MCE_INTEL=y
CONFIG_FB=y
CONFIG_FRAMEBUFFER_CONSOLE=y"""
if "AMD" in cpu_name:
    cpu_driver = """CONFIG_SMP=y
CONFIG_MICROCODE=y
CONFIG_MICROCODE_AMD=y
CONFIG_ACPI=y
CONFIG_CPU_FREQ=y
CONFIG_ACPI_CPPC_LIB=y
CONFIG_X86_AMD_PSTATE=y
CONFIG_PERF_EVENTS=y
CONFIG_PERF_EVENTS_AMD_POWER=y
CONFIG_HWMON=y
CONFIG_SENSORS_K10TEMP=y
CONFIG_THERMAL=y
CONFIG_X86_MCE=y
CONFIG_X86_MCE_AMD=y"""
if "nouveau" in gpu_name:
    gpu_driver = """CONFIG_DRM=y
CONFIG_DRM_KMS_HELPER=y
CONFIG_DRM_NOUVEAU=m"""
if "amdgpu" in gpu_name:
    gpu_driver = """CONFIG_DRM=y
CONFIG_DRM_KMS_HELPER=y
CONFIG_DRM_AMDGPU=y"""
def intro ():
    print ("╔════════════════════════════════════╗")
    print ("║   L3C[Linux creator custom core]   ║")
    print ("╚════════════════════════════════════╝")
    print ("")
    print ("╔═ Select version custom core")
    print ("╠══ 1. Minimalise")
    print ("╠══ 2. Custom")
    print ("╠══ 3. !! Download Core !!")
    print ("╚═ 0.Exit")
    #print ("╚═ help")   
def download_core ():
    print ("Choose version core:")
    print ("Version ||      Status     ||")
    print ("Load your version (select path)  0")
    print ("7.4-rc4 ||     Mainline    ||")
    print ("7.3     ||      Stable     ||")
    print ("7.2     || EOL 0.1.11.2026 ||")
    print ("7.1     ||       EOL       ||")
    print ("7.0     ||       EOL       ||")
    print ("6.19    ||       EOL       ||")
    print ("6.18    || LTS 01.12.2028  ||")
    print ("6.17    ||       EOL       ||")
    print ("6.16    ||       EOL       ||")
    print ("6.15    ||       EOL       ||")
    print ("6.14    ||       EOL       ||")
    print ("6.13    ||       EOL       ||")
    print ("6.12    ||   LTS 12.2027   ||")
    print ("5.19    ||       EOL       ||")
    print ("5.15.149||   LTS 12.2026   ||")
intro()
select_ver = int(input())
while select_ver < 0 or select_ver > 3:
    print ("Select 1-3")
    select_ver = int(input())
if select_ver == 1:
    print (" Selected mode Minimalise")
    mode = 1
if select_ver == 2:
    print (" Selected mode Custom")
    mode = 2
elif select_ver == 3:
    download_core()
    v = input(":")
    pref = v[:1]
    if v != "7.4-rc4":
        version = f"https://cdn.kernel.org/pub/linux/kernel/v{pref}.x/linux-{v}.tar.xz"
        subprocess.run(["wget", "-c", version], check=True)
    print ("Sucсessful download core")
elif select_ver == 0:
    print ("Exit")
if mode == 1:
    print("Which kernel version you want use?")
    download_core()
    v = input(":")
    pref = v[:1]
    if v != "7.4-rc4":
        version = f"https://cdn.kernel.org/pub/linux/kernel/v{pref}.x/linux-{v}.tar.xz"
        subprocess.run(["wget", "-c", version], check=True)
        subprocess.run(["rm", "-rf", os.path.expanduser(f"~/l3c/{name_tar}.tar.xz")]
    print ("Sucсessful download core")
    bluetooth = (input("Do you need bluetooth? [y/n]").lower())
    if bluetooth == "y":
        bluetooth = """CONFIG_BT=y
CONFIG_BT_RFCOMM=m
CONFIG_BT_BNEP=m
CONFIG_BT_HCIBTUSB=m"""
    elif bluetooth == "n":
        bluetooth = ""
    if ask_intel:
        ask_intel = (input("Do you need intel graphics? [y/n]").lower())
    if ask_intel == "y":
        intel_graphics = """CONFIG_DRM=y
CONFIG_DRM_KMS_HELPER=y
CONFIG_DRM_I915=y"""
    name_tar = f"linux-{v}"
    subprocess.run(["tar", "xf", os.path.expanduser(f"~/l3c/{name_tar}.tar.xz")], check=True)
    os.chdir(os.path.expanduser (f"~/l3c/{name_tar}"))
    subprocess.run(["rm", "-rf", (f"~/l3c/{name_tar}.tar.xz")])

    config = f"""{base}
{bluetooth}
{cpu_driver}
{gpu_driver}
{intel_graphics}
"""
    
    with open(os.path.expanduser(f"~/l3c/{name_tar}/.config"), "w") as f:
        f.write(config)
    print("!!WARNING!! it's operation long 15-30 minutes (depenched for your processor)")
    cont = input("Do you want continue? [y/n]").lower()
    if cont == "y":
        subprocess.run(["make", "olddefconfig"])
        subprocess.run(["make", "-j$(nproc)"])
        subprocess.run(["make", "modules"])
        subprocess.run(["make", "bindeb-pkg"])
        if len(name_tar) < 8:
            print(f"New kernel has build, path: /lib/modules/{name_tar}.0")
        elif len(name_tar) == 8:
            print(f"New kernel has build, path: /lib/modules/{name_tar}")
        activate = (input("Do you want activate new kernel?[y/n]").lower())
        if activate == "y":
            os.chdir(os.path.expanduser (f"~/l3c"))
            subprocess.run(["sudo", "dpkg", "-i", "*.deb"])
            subprocess.run(["sudo", "update-grub"])
            print("System need reboot for choose new kernel")
            reboot = (input("Reboot system now?[y/n]").lower())
            if reboot == "y":
                subprocess.run(["sudo", "reboot"])
            elif reboot == "n":
                print(f"reboot system and choose new kernel({name_tar}) in groob")
        elif activate == "n":
            print("New kernel isn`t activate")
    else:
        print("Abort")
elif mode == 2:
    print("Which kernel version you want use?")
    download_core()
    v = input(":")
    pref = v[:1]
    if v != "7.4-rc4":
        version = f"https://cdn.kernel.org/pub/linux/kernel/v{pref}.x/linux-{v}.tar.xz"
        subprocess.run(["wget", "-c", version], check=True)
        subprocess.run(["rm", "-rf", "~/l3c/wget-log"])
    print ("Sucсessful download core")
    name_tar = f"linux-{v}"
    subprocess.run(["tar", "xf", os.path.expanduser(f"~/l3c/{name_tar}.tar.xz")], check=True)
    os.chdir(os.path.expanduser (f"~/l3c/{name_tar}"))
    subprocess.run(["rm", "-rf", os.path.expanduser(f"~/l3c/{name_tar}.tar.xz")])
    os.chdir(os.path.expanduser (f"~/l3c"))
    DATA = json.load(open("drivers.json", encoding="utf-8"))

    DEVICES = {
        "CPU":       ("cpu", ["intel_other", "amd_other", "arm_soc", "cpu_frequency"]),
        "GPU":       ("gpu", ["intel_cpu", "amd_cpu", "amd_nvidia", "arm_gpu", "virtual_gpu"]),
        "Audio":     ("unclassified", ["audio_hda", "audio_sof", "audio_acp", "audio_soc",
                                       "audio_pci", "audio_usb", "audio_core"]),
        "Network":   ("internet", [c for c in DATA.get("internet", DATA)
                                   if c.startswith(("ethernet_", "wifi_"))] + ["wwan_modems"]),
        "Bluetooth": ("internet", ["bluetooth"]),
        "Drives":    ("unclassified", ["storage_sata", "storage_pata", "storage_scsi",
                                       "storage_nvme", "storage_mmc", "raid"]),
        "USB & input": ("unclassified", ["usb", "input_hid", "input_touch"]),
        "Sensors":   ("unclassified", ["sensors_hwmon", "sensors_iio", "rtc"]),
        "Security":  ("unclassified", ["watchdog", "tpm_ipmi", "hardware_crypto"]),
        "Virtual":   ("unclassified", ["virtualization"]),
    }

    used = {c for _, cats in DEVICES.values() for c in cats}
    DEVICES["Other"] = ("unclassified", [c for c in DATA.get("unclassified", DATA) if c not in used])

    def menu(title, items, zero):
        print("╔═" + title)
        for i, it in enumerate(items, 1):
            print(f"╠══ {i}. {it}")
        print(f"╚═ 0. {zero}")
        while True:
            v = input(": ").strip()
            if v.isdigit() and int(v) <= len(items):
                return None if v == "0" else int(v) - 1
            print(f"  Enter 0..{len(items)}")

    selected = []
    while True:
        n = menu("Select device", list(DEVICES), "Start build")
        if n is None:
            if input("!!WARNING!! it's operation long 15-30 minutes (depenched for your processor)?[y/n]").lower() == "y":
                break
            continue
        label, (group, cats) = list(DEVICES.items())[n]
        c = menu(f"Device {label}", cats, "Back")
        if c is None:
            continue
        cfgs = DATA.get(group, DATA).get(cats[c], [])
        for i, cfg in enumerate(cfgs, 1):
            sep = "╚═" if i == len(cfgs) else "╠══"
            print(f"{sep} {i}. {cfg}")
        v = input("number or all: ").strip()
        if v == "all":
            picked = cfgs
        elif v.isdigit() and 1 <= int(v) <= len(cfgs):
            picked = [cfgs[int(v) - 1]]
        else:
            picked = []
        if picked:
            selected += picked
            print(f"{len(picked)} selected, total {len(selected)}")

    lines = []
    for c in base + selected:
        line = c if c.endswith("=y") else c + "=y"
        if line not in lines:
            lines.append(line)
    config = 'config="""\n' + "\n".join(lines) + '\n"""'
    os.chdir(os.path.expanduser (f"~/l3c/{name_tar}"))
    with open(".config", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    subprocess.run(["make", "olddefconfig"])
    subprocess.run(["make", "-j$(nproc)"])
    subprocess.run(["make", "modules"])
    subprocess.run(["make", "bindeb-pkg"])
    if len(name_tar) < 8:
        print(f"New kernel has build, path: /lib/modules/{name_tar}.0")
    elif len(name_tar) == 8:
        print(f"New kernel has build, path: /lib/modules/{name_tar}")
    activate = (input("Do you want activate new kernel?[y/n]").lower())
    if activate == "y":
        os.chdir(os.path.expanduser (f"~/l3c"))
        subprocess.run(["sudo", "dpkg", "-i", "*.deb"])
        subprocess.run(["sudo", "update-grub"])
        print("System need reboot for choose new kernel")
        reboot = (input("Reboot system now?[y/n]").lower())
        if reboot == "y":
            subprocess.run(["sudo", "reboot"])
        elif reboot == "n":
            print(f"reboot system and choose new kernel({name_tar}) in groob")
    elif activate == "n":
        print("New kernel isn`t activate")
    

