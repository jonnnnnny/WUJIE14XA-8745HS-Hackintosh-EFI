# 来源、版本、许可证

## 底子（本仓库 EFI 的直接来源）

- **QiRanChenk/MECHREVO-WUJIE15XA-8745HS-Hackintosh**
  https://github.com/QiRanChenk/MECHREVO-WUJIE15XA-8745HS-Hackintosh
  OpenCore 1.0.8，macOS Tahoe 26.7.3，Ryzen 7 8745HS / Radeon 780M / MT7922 / YT6801 / SN6140。
  本仓库的 `EFI/` 原样来自该仓库（2026-11-28 拉取，`EFI/` 未改动），
  `ACPI-src-15xa-base/` 是该仓库的 SSDT 源码。
  原创部分（SSDT、tools、补丁本身）MIT；第三方组件遵循各自许可证。

## 14XA 备选（Extras-14XA/ 的来源）

- **mzhsy1/WUJIE14XA-Tahoe-EFI**
  https://github.com/mzhsy1/WUJIE14XA-Tahoe-EFI
  OpenCore 1.0.8，Tahoe 26.7.3，WUJIE14XA（WUJIE14-GX4HRXL），Ryzen 7 8845HS / Radeon 780M / Intel AX200。
  本仓库只取了它的 14XA ACPI（SSDT-CPUR / SSDT-EC-USBX / SSDT-WJ14PWR）、
  UTBMap.kext、acpi-source 和 HiDPI 脚本，放在 `Extras-14XA/` 里，默认不启用。
  注意：它的 Wi-Fi 是 AX200，和这台的 MT7922 不一样，**不要**照搬它的无线驱动。
  HiDPI 脚本原作者 bbbbrt，MIT，见 `Extras-14XA/HiDPI/` 里的许可证文件。
  另外，本仓库的 `assemble-efi.py` + `components.json` 照它的
  `assemble-efi.py` + `components.json` 做法改写：下载 ZIP 后先验整包 SHA-256，
  再逐文件验哈希，通过了才写进 `EFI/OC/Kexts/`。PhxBringup、AMFIPass 两项的
  地址和哈希直接取自它的 `components.json`，并在 2026-12-10 实测下载复验过；
  SimpleHDA 1.0.2 是同一天从官方 Releases 直下后算的哈希（见 MISSING-KEXTS.md）。

- **oboyoqknuuy29414-bit/wujie14xa-hackintosh**
  https://github.com/oboyoqknuuy29414-bit/wujie14xa-hackintosh
  WUJIE14XA，Ryzen 7 H 255 / Radeon 780M / MT7922，Tahoe 26.6，
  带 INSTALL / POST-INSTALL / TROUBLESHOOTING 文档。
  本仓库没有直接取它的文件，只参考了它的硬件记录（14 寸 2880×1800 120Hz、MT7922 实验性、
  触控板/声卡/外接屏的状态）写进 README / GUIDE。

## GPU 驱动

- **luuumi-dev/nullarc** 0.4.0-alpha
  https://github.com/luuumi-dev/nullarc
  Metal on AMD Radeon 780M / 760M / 740M for macOS Tahoe，Phoenix / Hawk Point，RDNA3。
  `PhxBringup.kext` 需从它的 Releases 单独下载，本仓库不含。

- **QiRanChenk/nullarc** fork（`hibernate-resume` / `hdmi-fb2` / `scaled-modes` 等分支）
  https://github.com/QiRanChenk/nullarc
  3 号仓库的外接屏、休眠恢复、HiDPI 缩放档、GFXOFF 依赖这个 fork，
  不是官方 nullarc 0.4.0。不要两边混装。

## 其他上游

- OpenCore 1.0.8：acidanthera/OpenCorePkg
- Lilu / VirtualSMC / AppleALC / NVMeFix / RestrictEvents / VoodooPS2 / BlueToolFixup：acidanthera
- VoodooI2C：VoodooI2C/VoodooI2C
- AirportMtkWlan：Arxusion/AirportMtkWlan（3 号仓库含竞态修复补丁，见上游仓库 `patches/`）
- AMDRyzenCPUPowerManagement / SMCAMDProcessor：trulyspinach/SMCAMDProcessor（3 号仓库含空闲模式补丁）
- AMFIPass 1.4.1：Dortania OpenCore-Legacy-Patcher payloads（dhinakg 独立仓库已 404，2026-12-03 复核）
- SimpleHDA 1.0.2：laobamac/SimpleHDA（2026-12-03 复核）
- yt6801-for-macOS（YT6801 DEXT）：MiniYv/yt6801-for-macOS
- GenSMBIOS：corpnewt/GenSMBIOS
- AMD 内核补丁：AMD-OSX/AMD_Vanilla

各第三方组件遵循其各自许可证；本仓库原创的说明文档（README / GUIDE / SOURCES 等）以 MIT 发布。
本仓库不含 macOS 安装器，不含 Apple 软件。
