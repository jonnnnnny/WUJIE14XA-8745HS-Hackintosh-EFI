# WUJIE14XA (Ryzen 7 8745HS / Radeon 780M) — macOS Tahoe OpenCore EFI

机械革命 无界14XA，Ryzen 7 8745HS + Radeon 780M，装 macOS 26 Tahoe 的 OpenCore 1.0.8 EFI。
底子是 3 号仓库 QiRanChenk 的 15XA 8745HS EFI（CPU、外设和这台完全一致），
再按 14XA（板号 WUJIE14-GX4HRXL、14 寸屏）做了适配说明和备选文件。

> 仅供学习研究。黑苹果不受 Apple 支持，使用风险自负。
> 显卡驱动 nullarc 还是 alpha，**不要当主力机，不要在唯一一块盘上装**。
> 先在 U 盘上试启动，确认能进安装器，再装到另一块盘上。

## 这台机器（以实拍硬件信息为准）

| 部件 | 型号 |
|---|---|
| 机型 / 主板 | MECHREVO WUJIE14XA / WUJIE14-GX4HRXL，Win11 Pro 26H2 |
| CPU | AMD Ryzen 7 8745HS w/ Radeon 780M Graphics，八核 |
| 核显 | AMD Radeon 780M Graphics（RDNA3，12 CU） |
| 内存 | 英睿达 32GB DDR5 5600MHz |
| 显示器 | TL140ADXP，14 英寸（同机型另一份记录为 2880×1800 120Hz eDP，见下文“14 寸屏注意”） |
| 硬盘 | CT1000P3PSSD8 1TB + 致态 ZHITAI TiPlus7100 1TB（两块 1TB NVMe，macOS 装其中一块，另一块留给 Windows，别搞错） |
| 声卡 | Senary Audio / AMD High Definition Audio Device（上游对应 Conexant SN6140，`alcid=21`） |
| 网卡 | MediaTek Wi-Fi 6E MT7922 160MHz + Motorcomm YT6801 千兆有线 |

SMBIOS：`MacBookPro16,1`，三码已清空（见 `EFI/OC/config.plist`，Serial / MLB / UUID 均为空，ROM 全零）。
请用 GenSMBIOS / macserial 自己生成，ROM 填本机有线网卡 MAC，不要用别人的三码，
也不要把 P320 那台的三码填到这里。

## 本仓库有什么

```
EFI/                    OpenCore 1.0.8 EFI（BOOT + OC），底子来自 3 号仓库，未改动
  BOOT/BOOTx64.efi
  OC/OpenCore.efi
  OC/config.plist       已核对：三码为空，boot-args 见下文
  OC/ACPI/              SSDT-EC-USBX-WUJIE / SSDT-PLUG-ALT / SSDT-BAT-WUJIE / SSDT-AC0-WUJIE
  OC/Drivers/           HfsPlus / OpenCanopy / OpenRuntime / ResetNvramEntry / apfs_aligned
  OC/Kexts/             20 个 kext（见“缺的 3 个”——config 里引用了 27 项，含子 kext）
  OC/Resources/         OpenCanopy 主题/字体/声音
  OC/Tools/
Extras-14XA/            14XA 备选文件，默认不启用，见 Extras-14XA/README-14XA.md
  SSDT-CPUR.aml / SSDT-EC-USBX.aml / SSDT-WJ14PWR.aml
  UTBMap.kext
  acpi-source-14xa/
  HiDPI/                1 号仓库的一键 HiDPI 脚本（原作者 bbbbrt，MIT）
ACPI-src-15xa-base/     3 号仓库的 SSDT 源码（.dsl）
GUIDE.md                详细使用指导：从 U 盘试启动，到装到另一块盘，到进系统后装 nullarc
POST-INSTALL.md         安装后验证清单与修改内容：实测状态表、逐项验证、boot-args 恢复、HDMI 外接说明
MISSING-KEXTS.md        缺的 3 个 kext：去哪里下、放哪里、为什么仓库里没有
assemble-efi.py         自动补 3 个 kext 的脚本（照 1 号仓库 mzhsy1 的下载+验 SHA-256 做法）
download-tahoe-image.py 下 Tahoe 在线恢复镜像的脚本（OpenCorePkg macrecovery，约 917MB）
AGENT-USB-PROMPT.md     给其他 Agent 的提示词：只读检查硬件 + 写入安装 U 盘（不装系统、不抹内置盘）
components.json         3 个 kext 的上游地址和 SHA-256（ZIP 整包 + 逐文件）
SOURCES.md              全部来源、版本、许可证、致谢
CHECKSUMS.txt           本仓库文件的 SHA-256（EFI 二进制文件以此为准）
```

## 先核对过的关键点（2026-11-28）

- `config.plist` 可解析。`PlatformInfo > Generic`：SystemProductName `MacBookPro16,1`，
  SystemSerialNumber / MLB / SystemUUID 均为空，ROM 全零。
- boot-args（原样，未改）：
  `keepsyms=1 ipc_control_port_options=0 -nohe -amfipassbeta amfi=0x80 amfi_get_out_of_my_way=0x1 phxdebug=1 alcid=21 ryzenidle=1 dk=0x8001 phxkick=0 wujiexhci=1 phxgfxoff=1 phxfb2=1 phxfb3=1`
- `phxgfxoff=1`、`phxfb2=1`、`phxfb3=1` 只有用 QiRanChenk/nullarc fork 才有效，
  用官方 nullarc 0.4.0 时这三个参数无效果（外接屏、休眠恢复、GFXOFF 断电都不走这条路）。
  详见 GUIDE.md。
- config 里 Kernel Add 共 27 项，其中 3 个 kext 仓库里没有，必须先补：
  `PhxBringup.kext`、`AMFIPass.kext`、`SimpleHDA.kext`。
  推荐跑 `python3 assemble-efi.py` 自动下载并验 SHA-256（见 MISSING-KEXTS.md），
  不补就直接拿去启动，OpenCore 会报缺 kext。
- 有线网卡 YT6801 不在 EFI 里，它是系统内安装的 DEXT（MiniYv/yt6801-for-macOS），
  boot-arg `dk=0x8001` 已在 config 里，进系统后再装。

## 14 寸屏注意（和 15XA 最大的不同）

3 号仓库是 15XA，内屏 2560×1600，它的 HiDPI 缩放档（1280×800 / 1440×900 / 1920×1200）
是按那块屏写的。14XA 的屏是 TL140ADXP，同机型另一份记录写的是 14 寸 2880×1800 120Hz eDP，
原生分辨率、HiDPI 档位不能直接照搬 15XA 的数字。

做法：先按 GUIDE.md 进系统，看“显示器”里实际报的原生分辨率，再用
`Extras-14XA/HiDPI/` 里 1 号仓库的一键 HiDPI 脚本按本机实际分辨率开 HiDPI，
不要先改 config 里的任何显示参数。

## 能用 / 不能用的预期（按上游仓库，不是保证）

按 3 号仓库的说法：CPU、780M Metal 加速（nullarc，需单独安装）、MT7922 Wi-Fi/蓝牙、
YT6801 有线（DEXT）、声卡（扬声器、内置麦克风）、I2C 触控板、PS/2 键盘/亮度键、
电池/电源、NVMe、UVC 摄像头、HDMI/USB-C 外接、休眠（S4）都已验证。
按 2 号 14XA 仓库的说法：触控板、声卡、外接屏、Wi-Fi 在那台上仍是缺 / 实验性。
两份记录有出入，**以你这台实测为准，不要把任何一项当成已保证**。

共性短板（所有 780M + nullarc 方案都一样）：
无硬件视频解码（VCN 未驱动，HEVC/H.264 靠 CPU 软解）、USB4 不可用、
Photo Booth 可能黑屏或画面上下颠倒、截屏/录屏路径未实现、
外接 4K60 不行（像素时钟上限 340 MHz）、nullarc alpha 阶段可能 panic / 杀进程。
另一台 8845HS 迷你主机（GEM12）的实测记录里，开 GPU 接管后出现过 16 次内核 panic
和 Safari 等进程被 SIGKILL——那是同一套 nullarc 0.4.0 的风险，不是这份 EFI 独有的。

## 详细步骤

见 [GUIDE.md](GUIDE.md)，按顺序走：备份 → 补 3 个 kext → 填三码 → U 盘试启动 →
装到另一块盘 → 进系统装 nullarc → 装 YT6801 → 睡眠/更新注意事项 → 排障。

## 来源

底子：QiRanChenk/MECHREVO-WUJIE15XA-8745HS-Hackintosh（OpenCore 1.0.8，Tahoe 26.7.3）。
14XA 备选：mzhsy1/WUJIE14XA-Tahoe-EFI、oboyoqknuuy29414-bit/wujie14xa-hackintosh。
GPU 驱动：luuumi-dev/nullarc 0.4.0-alpha，及 QiRanChenk/nullarc fork（外接屏/休眠/HiDPI 分支）。
完整来源、版本、许可证见 [SOURCES.md](SOURCES.md)。
