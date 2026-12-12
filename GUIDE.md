# 使用指导 — WUJIE14XA 8745HS / 780M，装到另一块盘上

目标系统：macOS Tahoe 26（26.7.3，Darwin 25.6.0），OpenCore 1.0.8。
全程只在你这台 WUJIE14XA（8745HS / 780M / MT7922 / YT6801 / 32GB DDR5）上验证思路，
**没有在任何一台真机上替你跑通过**，每一步以你实测为准，出问题先停、留好回退路。

---

## 0. 开始前：备份与确认（不要跳过）

1. **确认 Windows 在哪块盘。** 你有两块 1TB NVMe：CT1000P3PSSD8 1TB、致态 TiPlus7100 1TB。
   在 Windows 磁盘管理里看清楚：Windows 系统盘是哪一块、盘号、分区。
   macOS 要装到**另一块**上。装之前把那块盘里要留的东西拷出来，安装会抹掉整块盘。
2. **备份现有 EFI。** 如果 Windows 的 ESP 里已有 EFI，先备份出来。
   之后只往 U 盘 EFI 和目标盘 EFI 里写东西，**不要覆盖 Windows 盘的 EFI**。
3. **准备一个 16GB 以上 U 盘**（做 macOS 安装器 + 试启动 EFI 用），和一台能联网的电脑。
4. **准备 macOS Tahoe 安装器。** Windows 上跑本仓库的脚本下在线恢复镜像（约 917MB）：

   ```bash
   py download-tahoe-image.py
   ```

   脚本会下 OpenCorePkg 1.0.8、验 SHA-256、只解出 `macrecovery.py`，
   再用 Tahoe 的 board-id（`Mac-CFF7D910A743CAAF`，必须带 `-os latest`，
   不带拉到的是 Sequoia）从苹果服务器下 `com.apple.recovery.boot/BaseSystem.dmg`。
   下完把 U 盘格成 FAT32（GUID），把 `EFI/` 和 `com.apple.recovery.boot/` 拷到 U 盘根目录。
   注意：在线恢复进安装器后还要联网下完整系统，有线 YT6801 在恢复环境里用不了
   （DEXT 是进系统后才装），只能指望 MT7922 Wi-Fi；恢复环境没网就改离线路线：
   有 Mac 时下 `InstallAssistant.pkg`（约 18.4GB）用 `createinstallmedia` 做盘。
   不要用来源不明的完整安装器。本仓库不含 macOS 安装器，只含 EFI 和下载脚本。
5. **接受风险。** nullarc 是 alpha，SIP / AMFI 要放宽（config 里 `csr-active-config` 已放宽，
   boot-args 里有 `amfi=0x80 amfi_get_out_of_my_way=0x1`），系统更新可能把 nullarc 的
   Metal 插件删掉（见第 7 节）。不要在这台机器上放唯一一份重要数据。

BIOS 方面：先确认 Secure Boot 是关的，否则 OpenCore 无法启动。
进 BIOS 的键以机械革命本机为准（开机按 F2 / Del，看到 logo 就按）。
其他 BIOS 项不要乱改，先按上游仓库的默认走，启动不了再逐项排查。

---

## 1. 补 3 个缺的 kext（先做，否则启动报错）

本仓库的 `EFI/OC/Kexts/` 里有 20 个 kext，`config.plist` 的 Kernel Add 里引用了 27 项，
其中 3 个因许可证原因上游仓库里没有，必须补齐再启动。

推荐跑脚本（做法照 1 号仓库 mzhsy1 的 assemble-efi.py + components.json，
下载后先验 ZIP 的 SHA-256、再逐文件验哈希，通过了才放进 Kexts）：

```bash
python3 assemble-efi.py
```

跑完会打印 3 行下载记录和一行 `validate: config.plist references all present`，
再用 `python3 assemble-efi.py --verify-only` 复核一遍，3 个都显示 OK 才算补齐。
手动下载见下表和 [MISSING-KEXTS.md](MISSING-KEXTS.md)：

| kext | 去哪里下 | 版本 |
|---|---|---|
| `PhxBringup.kext` | luuumi-dev/nullarc 的 Releases，`nullarc-v0.4.0-alpha.zip` 里的 `EFI/OC/Kexts/` | 0.4.0-alpha |
| `AMFIPass.kext` | Dortania OCLP 仓库 payloads/Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip（dhinakg 独立仓库已 404） | 1.4.1 |
| `SimpleHDA.kext` | laobamac/SimpleHDA 的 Releases | 1.0.2 |

只放 kext 文件夹本身（`XXX.kext` 整个文件夹），不要改名，不要只拷里面的单个文件。
放完核对一遍：`EFI/OC/Kexts/` 里应该出现上面 3 个文件夹。
详见 [MISSING-KEXTS.md](MISSING-KEXTS.md)。

**不要**从 1 号仓库（mzhsy1，AX200 机型）抄 `ForbiddenItlwm.kext` / `IntelBluetoothFirmware.kext`，
那是给 Intel AX200 用的，你这台是 MT7922，用 3 号仓库的 `AirportMtkWlan.kext` + `SimpleMtkBtFw/Patcher`。

---

## 2. 填三码（再做，否则无法登录 iCloud / iMessage）

用 GenSMBIOS（corpnewt/GenSMBIOS）或 `macserial`，机型选 `MacBookPro16,1`，生成一组：

- `EFI/OC/config.plist` → `PlatformInfo > Generic`：
  - `SystemSerialNumber`：生成的序列号
  - `MLB`：生成的主板序列号
  - `SystemUUID`：生成的 UUID
  - `ROM`：填本机有线网卡 YT6801 的 MAC 地址（6 字节，不是 Wi-Fi 的随机私有地址）

本仓库发出来的 config 里这四项是空 / 全零，**不要直接用空值启动后登录 Apple ID**，
也不要填 P320 那台的三码（三码是一机一用的）。

填完用 ProperTree 或 `ocvalidate`（OpenCore 1.0.8 自带）检查一遍 config 能解析，
确认 `EFI/BOOT/BOOTx64.efi`、`EFI/OC/OpenCore.efi` 都在。

---

## 3. U 盘试启动（先试，别直接装）

1. 把 macOS Tahoe 安装器写到 U 盘（macOS 下用 `createinstallmedia`，或按安装器说明操作）。
2. 把本仓库的 `EFI` 文件夹整个拷到 U 盘的 EFI 分区根目录，最终是
   `EFI/BOOT/BOOTx64.efi` 和 `EFI/OC/OpenCore.efi`。
   U 盘上原有的 EFI 先备份，不要直接覆盖。
3. **安装阶段改一次 boot-args（重要，按 3 号仓库的安装要点）：**
   在 `config.plist` 的 `boot-args` 里**加上** `-phxbringupoff`，
   并**去掉** `amfi=0x80 amfi_get_out_of_my_way=0x1 -amfipassbeta`。
   安装器里没有 GPU 加速，这是正常的，先不要装 nullarc。
   原 boot-args 是：
   `keepsyms=1 ipc_control_port_options=0 -nohe -amfipassbeta amfi=0x80 amfi_get_out_of_my_way=0x1 phxdebug=1 alcid=21 ryzenidle=1 dk=0x8001 phxkick=0 wujiexhci=1 phxgfxoff=1 phxfb2=1 phxfb3=1`
4. 关机，插 U 盘，开机按启动菜单键（机械革命一般是 F7 / F12，以本机为准），选 U 盘的 UEFI 启动项，
   应该看到 OpenCore 菜单，选 macOS 安装器。
5. 能进安装器、能看到磁盘，就说明 EFI 底子通了。
   进不去时记下卡在哪一步（跑码停在哪行、黑屏有没有背光、重启是跑码时还是进安装界面后），
   按第 8 节排障，不要同时改好几处。

---

## 4. 装到另一块盘上

1. 在安装器的“磁盘工具”里，选中**目标盘（另一块 1TB，不是 Windows 那块）**，
   再次确认盘名、容量、序列号和第 0 节里记下的 Windows 盘对不上，再抹掉。
   格式：APFS，分区表：GUID 分区图。只抹目标盘。
2. 退出磁盘工具，选目标盘安装 macOS Tahoe。
   安装中途会重启两三次，**每次重启都要回到 OpenCore 菜单，选硬盘上新出现的
   “macOS 安装器”那一项继续装**，不要选 Windows，也不要重新选 U 盘。
   选错了会从头再来，看起来像每次都在同一步重启——这是 P320 那台上已经踩过的坑。
3. 装完进系统先别急着装 nullarc，先确认：能进桌面、键盘/触控板能用、USB 能用、
   磁盘是目标盘、Windows 盘还在且能进（重启选 Windows 验证一次）。

---

## 5. 进系统后：装 nullarc（780M 显卡接管）

1. **恢复 boot-args：** 把第 3 节安装阶段加的 `-phxbringupoff` 去掉，
   把 `amfi=0x80 amfi_get_out_of_my_way=0x1 -amfipassbeta` 加回去，
   恢复成仓库原样的 boot-args（见 README）。
2. 按 nullarc 官方文档装 GPU 部分：下载 `nullarc-v0.4.0-alpha.zip`，
   按其 `docs/INSTALL.md` 走（`PhxBringup.kext` 已在第 1 节放进 EFI，
   系统内还要装 PhxAccel 等用户态组件，一般是 `sudo ./install.sh --windowserver`，
   按上游当时的说明走，装完按提示重启两次）。
   本仓库不含 nullarc 的安装脚本，不要用别的版本混装。
3. **注意版本分叉：** `phxgfxoff=1`、`phxfb2=1`、`phxfb3=1` 只有用
   QiRanChenk/nullarc fork（`hibernate-resume` / `hdmi-fb2` / `scaled-modes` 分支）
   才有效。用官方 nullarc 0.4.0 时这三个参数无效果，
   外接屏、休眠恢复、GFXOFF 断电、HiDPI 缩放档都不走这条路。
   要外接屏 / 休眠 / HiDPI 全套，按 3 号仓库的说明换 fork 分支；
   只要内屏能用，先用官方 0.4.0 也可以，不要两边混着装。
4. 验证：进系统后看“关于本机 → 显示器”里是不是 `PhxAMDFB`（GPU 接管），
   还是 `.Display_boot`（固件帧缓冲）。前者流畅、后者卡顿但稳定。
   如果开 GPU 接管后 Safari 等进程被杀、频繁 panic，先退回固件帧缓冲模式，
   按第 8 节处理，不要硬扛。

---

## 6. 进系统后：网卡、声卡、睡眠、HiDPI

- **有线 YT6801：** 装 MiniYv/yt6801-for-macOS 的 DEXT，在“系统设置 → 隐私与安全性”里允许驱动扩展，
  重启。boot-arg `dk=0x8001` 已在 config 里，不要删。
- **无线 MT7922：** `AirportMtkWlan.kext` + `SimpleMtkBtFw/Patcher` 已在 EFI 里。
  Wi-Fi 能连但不稳定时，先看 2 号 14XA 仓库的无线一节（MT7922 在那台上是实验性的），
  不要同时装 Intel 的无线驱动。
- **声卡：** `alcid=21`（SN6140）已在 boot-args 里，`SimpleHDA.kext` 已在第 1 节补好。
  扬声器 / 耳机先测，内置麦克风在部分机型上走 AMD ACP、无 macOS 驱动，可能不可用。
- **睡眠：** 这台固件没有可用的 S3，只能休眠（S4）。
  按 3 号仓库：`sudo pmset -a hibernatemode 25 standby 0 autopoweroff 0 powernap 0 disablesleep 0`，
  再配 `WujieSleepPolicy.kext`（已在 EFI 里）+ fork 版 nullarc + `tools/phxwake`（在上游 3 号仓库里）。
  **不配睡眠就先关掉它：** `sudo pmset -a disablesleep 1`，否则直接睡眠后可能无法唤醒。
  唤醒要按电源键；一次失败的睡眠可能让 MT7922 失灵，需彻底断电（关机、拔电源、长按电源键 20 秒）才能恢复。
- **内屏 HiDPI：** 先看“显示器”里实际报的原生分辨率（14XA 可能是 2880×1800，不是 15XA 的 2560×1600），
  再用 `Extras-14XA/HiDPI/` 里 1 号仓库的一键 HiDPI 脚本按本机实际分辨率开，
  不要直接照搬 15XA 的 1280×800 / 1440×900 / 1920×1200。
- **外接屏：** HDMI / USB-C 外接要 fork 版 nullarc + 3 号仓库 `tools/hdmi` 里的 `hdmid` 服务，
  像素时钟上限 340 MHz，4K60 不行。先保证内屏能用，再碰外接屏。

---

## 7. 把 EFI 从 U 盘移到目标盘（脱离 U 盘启动）

1. 先用 U 盘 EFI 进一次 macOS，确认能进系统。
2. 在 macOS 终端里挂载目标盘的 EFI 分区（一般是 `disk0s1`，类型 EFI，先用 `diskutil list` 确认是目标盘，不是 Windows 盘），
   也挂上 U 盘的 EFI 分区，把 U 盘里那份 EFI 文件夹（**含你填好的三码和改过的 config**）整个拷到目标盘的 EFI 分区里。
   **不要从 GitHub 重新下载一份覆盖**，那样会丢三码和你改过的 boot-args。
3. 进 BIOS，把启动顺序里目标盘调到第一位，保存。
4. 拔掉 U 盘重启，验证能直接进 OpenCore 菜单、选 macOS。
5. U 盘先留着别格，等稳定了再说。目标盘 EFI 改动前先备份一份。

---

## 8. 系统更新与排障

- **系统更新前先备份 EFI。** 26.7.2 → 26.7.3 实测：OpenCore 的 kext 和辅助内核集合不用动，
  但更新会重建 `CoreTypes.bundle/Contents/Library`，把 nullarc 的 `PhxGPU` 删掉，
  结果是 Metal 设备数为 0，WindowServer 连崩 3 次后退回固件帧缓冲。
  按 3 号仓库的 `tools/phxboot/phxboot-autorestore.patch` 处理（在上游 3 号仓库里，不在本仓库里）。
- **不要日常加 `debug=0x100`：** panic 后会停在黑屏上全核空转，一小时耗掉大半电池。
  跑码排查时再加，平时用 `keepsyms=1` 就够了。
- **常见问题：**
  - 开机直接进 Windows：启动顺序里目标盘没排第一，或 EFI 没拷到目标盘 EFI 分区，回到第 7 节。
  - 安装中途重启后从头再来：重启后选错启动项了，回到第 4 节第 2 步。
  - OpenCore 报缺 kext：回到第 1 节，确认 3 个 kext 已放进 `EFI/OC/Kexts/`。
  - 黑屏有背光：先确认是不是 nullarc / 帧缓冲问题，退回固件帧缓冲模式（去掉 GPU 接管）看能不能进桌面，
    再看 3 号仓库的 GPU 接管文档。
  - Wi-Fi / 蓝牙不稳：先确认只装了 MT7922 那套，不要混装 Intel 的无线驱动。
  - 睡眠后无法唤醒 / MT7922 失灵：先 `pmset disablesleep 1` 关睡眠，再按第 6 节彻底断电恢复。

---

## 9. 本仓库没包含的东西（去上游拿）

- macOS Tahoe 安装器（自己下）。
- nullarc 的系统内安装包（`nullarc-v0.4.0-alpha.zip`，去 luuumi-dev/nullarc Releases 下）。
- 3 号仓库的 `tools/`（`tools/hdmi`、`tools/phxwake`、`tools/gpuclk`、`tools/gpucg`、
  `tools/powerbar`、`tools/cppc`、`tools/phxboot` 等，去 QiRanChenk/MECHREVO-WUJIE15XA-8745HS-Hackintosh 里拿，
  按那边的说明装，不要和官方 nullarc 混装）。
- YT6801 的 DEXT（去 MiniYv/yt6801-for-macOS 下）。
