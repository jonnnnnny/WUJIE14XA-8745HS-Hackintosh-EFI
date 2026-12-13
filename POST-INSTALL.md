# 安装后验证清单与修改内容 — WUJIE14XA 8745HS / 780M

macOS Tahoe 联网安装完成、进入桌面之后，按这份文档逐项验证、逐项修改。
顺序不要跳：**先关睡眠 → 验基础 → EFI 移到目标盘 → 装 nullarc → 有线网卡 → 其余**。
每改一处，重启验证一次再改下一处；出问题先退回上一步，不要同时改好几处。

状态口径：`✅` 本机实测通过，`❌` 本机实测不通过，`☐` 还没验。
只有真机上试过才改状态，不要按上游仓库的说法预填。

---

## 1. 本机实测状态（2026-12-12 更新）

| 日期 | 项目 | 状态 | 备注 |
|---|---|---|---|
| 2026-12-12 | 联网安装 macOS Tahoe 到目标盘（`macos_disk`） | ✅ | 在线恢复路线，MT7922 Wi-Fi 完成下载；中途进度约 85%、显示剩余约 3 小时 20 分钟，实际装完进桌面 |
| 2026-12-12 | HDMI 接外接显示器 | ❌ | 不显示。官方 nullarc 0.4.0 不支持外接屏，属预期，见第 4 节 |
| — | 扬声器 / 耳机 / 内置麦克风 | ☐ | 声卡是否出声未确认，`alcid=21` 冻结中，见第 5 节 |
| 2026-12-13 | nullarc 显卡接管 | ✅ | 恢复 amfi 三件套后 10:34 boot：`PhxAMDFB on the panel: 1`，WindowServer frames 3264，显示为内建显示器；缺 amfi 时 WindowServer 连崩、fail-safe 退回固件帧缓冲（见记录） |
| — | EFI 移到目标盘、脱离 U 盘启动 | ☐ | |
| 2026-12-13 | YT6801 有线网卡（DEXT） | ☐ | /Library/DriverExtensions 为空，DEXT 未装；安装包 YT6801-Installer-1.0.13.dmg 在 Downloads |
| — | Windows 双系统仍可进 | ☐ | |
| — | 电池电量 / 充电状态显示 | ☐ | |
| — | 触控板手势 / 键盘亮度键 | ☐ | |
| — | 蓝牙、摄像头、USB 口 | ☐ | |
| 2026-12-12 | 内屏分辨率 | ✅ | 分辨率正常，但 HiDPI 缩放未开、字体很小；2026-12-13 设备报告：2880×1800、scale_factor 1；接管后显示为内建显示器；系统设置仍只有 2880×1800 一档（勾显示所有分辨率也无缩放档），已切 QiRanChenk scaled-modes fork（只换 PhxAccel，官方备份在桌面 nullarc-backup-*）：系统设置出现 2880/1920/1440 三档，1920×1200 HiDPI scale 2 逻辑生效但实际花屏（scaler 步长不对，画面平铺错位），远程切不回原生，待回退官方版；亮度可调 |
| — | 睡眠 / 休眠唤醒 | ☐ | 未配好之前保持禁用，见第 2 节 |

---

## 2. 第一步修改：先关睡眠

睡眠还没配好之前，先禁用，防止合盖或手动睡眠后无法唤醒
（一次失败的睡眠还可能让 MT7922 失灵，需彻底断电才能恢复）：

```bash
sudo pmset -a disablesleep 1
```

验证：`pmset -g | grep SleepDisabled` 显示 `1`。
配休眠（S4）是后面的事，见第 7 节；在此之前不要合盖测试睡眠。

---

## 3. 基础验证清单

逐项试，试完把结果填回第 1 节的表：

| 项目 | 怎么验 | 通过标准 | 不通过时先查 |
|---|---|---|---|
| 系统版本 | 关于本机 | macOS Tahoe 26.x，机型 MacBookPro16,1 | 版本不对先别更新系统，见第 8 节 |
| 键盘 | 打字、Fn 组合键 | 按键正常 | 亮度键单独记，属 BrightnessKeys 范围 |
| 触控板 | 移动、点按、双指滚动 | 指针跟手、手势可用 | I2C 触控，查 VoodooI2C 是否加载 |
| Wi-Fi（MT7922） | 连家里 Wi-Fi，用 30 分钟 | 不掉线、速度可接受 | 不要混装 Intel 无线驱动 |
| 蓝牙 | 配对耳机或鼠标 | 能配对、能用 | SimpleMtkBt 两件套在 EFI 里 |
| 电池 | 菜单栏电量、插拔电源 | 电量百分比和充电状态都对 | 电池走 SSDT-BAT/AC0 + SMCBatteryManager；不要启用 Extras-14XA 的 SSDT-WJ14PWR（它故意隐藏电池） |
| USB | U 盘、鼠标各插一遍 | 能识别 | 记下哪个口不行 |
| 摄像头 | Photo Booth | 有画面（上游记录可能上下颠倒） | 颠倒属已知问题，先记录 |
| 扬声器 | 放一段音乐 | 有声、无爆音 | 见第 5 节，先别改 alcid |
| Windows | 重启选 Windows | 能正常进 Windows | 进不去先查启动顺序，别动 Windows 盘 EFI |

---

## 4. 显示：nullarc 与外接屏

### 4.1 先确认当前状态

关于本机 → 显示器，看写的是哪个：

- `.Display_boot`：固件帧缓冲，CPU 软画，卡顿正常，**外接屏不会亮**。
- `PhxAMDFB`：nullarc 已接管 780M，内屏应流畅。

### 4.2 修改：恢复 boot-args 并装 nullarc

安装阶段 config 里加了 `-phxbringupoff`、去掉了 amfi 三项。
进系统后要恢复成日常版（改目标盘那份 config，U 盘那份留作回退）：

| | 安装阶段 | 日常（恢复后） |
|---|---|---|
| `-phxbringupoff` | 有 | **去掉** |
| `amfi=0x80 amfi_get_out_of_my_way=0x1 -amfipassbeta` | 无 | **加回去** |

日常 boot-args 全文（与仓库 config 原样一致）：

```
keepsyms=1 ipc_control_port_options=0 -nohe -amfipassbeta amfi=0x80 amfi_get_out_of_my_way=0x1 phxdebug=1 alcid=21 ryzenidle=1 dk=0x8001 phxkick=0 wujiexhci=1 phxgfxoff=1 phxfb2=1 phxfb3=1
```

然后下官方 `nullarc-v0.4.0-alpha.zip`，按其 `docs/INSTALL.md` 装系统内组件
（一般 `sudo ./install.sh --windowserver`，装完按提示重启两次）。
`PhxBringup.kext` 已在 EFI 里，不要重复放。

验证：显示器变 `PhxAMDFB`、界面流畅、Safari 不被杀、无频繁 panic。
若接管后进程被杀或 panic，先退回固件帧缓冲，不要硬扛。

### 4.3 HDMI 外接屏（本机实测不显示）

- 官方 nullarc 0.4.0 只点内屏，HDMI / USB-C 外接还没做，不显示是预期，不是线的问题。
- 要外接：换 3 号作者 QiRanChenk 的 fork 版 nullarc（`hdmi-fb2` 分支）
  \+ 其仓库 `tools/hdmi` 的 `hdmid` 服务。boot-args 里 `phxfb2=1 phxfb3=1` 已在，
  在官方版上无效，换 fork 后才生效。
- 像素时钟上限 340 MHz：4K60 不行，4K30 / 2560×1440 60Hz 这类可以。
- 官方版与 fork 版**不要混装**，要换整套换；换之前备份当前能用的 EFI 和 nullarc 安装状态。
- 便宜的排查先做：显示器输入源切到对应 HDMI 口、同一根线在 Windows 下能亮。

---

## 5. 声卡：先测，再决定改不改

当前配置：`alcid=21` + SimpleHDA 1.0.2（按 Conexant SN6140 配的）。
本机声卡在 Windows 里叫 Senary Audio，具体 codec 还没核实，**alcid 冻结在 21**。

验证顺序：扬声器 → 耳机孔 → 内置麦克风（麦克风可能走 AMD ACP、无驱动，不可用属已知可能）。

- 扬声器有声：冻结解除，alcid 保持 21，不用再查。
- 没声：不要逐个试 layout-id。先回 Windows 采集硬件 ID
  （设备管理器 → Senary Audio → 属性 → 详细信息 → 硬件 ID，
  记 `VEN_14F1&DEV_` 后四位），拿到 DEV 再决定：
  DEV 是 `1F87`（SN6140）说明方向对、查 SimpleHDA 加载；
  是别的型号则 21 不适用，备选是 1 号仓库的 VoodooHDA_BL 3.7.1
  （通用直驱，可能出声，音质和切换弱于 AppleALC 路线）。

---

## 6. 修改：EFI 移到目标盘（脱离 U 盘）+ 有线网卡

### 6.1 EFI 移到目标盘

1. `diskutil list` 确认目标盘（macOS 那块 1TB）和它的 EFI 分区，
   **不要碰 Windows 盘的 EFI 分区**。
2. 挂载目标盘 EFI 分区和 U 盘 EFI 分区，把 U 盘里那份 `EFI` 文件夹
   （含已填三码和改过的 config）整个拷过去。
   **不要从 GitHub 重新下载覆盖**，会丢三码和 boot-args 修改。
3. 目标盘那份 config 按第 4.2 节恢复日常 boot-args；U 盘那份原样保留当回退。
4. BIOS 启动顺序把目标盘排第一，拔 U 盘重启，
   验证能进 OpenCore 菜单并选 macOS、也能选 Windows。
5. U 盘留着别格；改目标盘 EFI 前先备份一份到别处。

### 6.2 YT6801 有线网卡

装 MiniYv/yt6801-for-macOS 的 DEXT，在系统设置 → 隐私与安全性里允许驱动扩展，重启。
boot-arg `dk=0x8001` 已在 config 里，不要删。
验证：插网线后系统设置 → 网络里出现有线连接、能拿到 IP。
（恢复/安装环境里有线用不了是正常的，DEXT 是进系统后才装的。）

---

## 7. 后续修改（显卡接管稳定后再做）

- **HiDPI**：先看“显示器”实际报的原生分辨率和刷新率，再用
  `Extras-14XA/HiDPI/` 的脚本按本机实际档位开（同机型记录 2880×1800，
  推荐缩放 1920×1200）；不要照搬 15XA 的 2560×1600 档位。
  fork 版 nullarc 的 `scaled-modes` 分支是另一条路，两条不要同时上。
- **休眠（S4）**：这台固件没有可用 S3，只能休眠。需要 fork 版 nullarc
  （`hibernate-resume` 分支）+ `WujieSleepPolicy.kext`（已在 EFI）+ 3 号仓库
  `tools/phxwake`，再执行
  `sudo pmset -a hibernatemode 25 standby 0 autopoweroff 0 powernap 0 disablesleep 0`。
  没配齐之前保持第 2 节的禁用状态。唤醒按电源键。
- **外接屏**：见第 4.3 节，换 fork 整套。

---

## 8. 系统更新与备份纪律

- **macOS 先别更新。** 更新会重建组件、删掉 nullarc 的 Metal 插件（PhxGPU），
  表现为 Metal 设备数为 0、WindowServer 连崩后退回固件帧缓冲。
  要更新先备份 EFI，并准备按 3 号仓库 `tools/phxboot` 的自动恢复补丁处理。
- 每次改 config / kext 前备份当前能用的 EFI，备份里含三码，**不要提交到 GitHub**。
- 日常不要加 `debug=0x100`（panic 后黑屏全核空转耗电），跑码排查时再加。
- nullarc 是 alpha：不要在这台上放唯一一份重要数据。

---

## 9. 验证结果记录模板

每验完一项，在第 1 节表格改状态，并在这里补一行：

```
日期 / 项目 / 结果（✅/❌）/ 当时配置（官方或 fork nullarc、boot-args 是否已恢复）/ 备注
2026-12-12 / 联网安装进桌面 / ✅ / 在线恢复，MT7922 下载 / 中途显示剩余约 3 小时 20 分钟
2026-12-12 / HDMI 外接 / ❌ / 待确认官方或 fork / 官方版预期不支持
2026-12-12 / 内屏分辨率 / ✅ / — / 分辨率正常，HiDPI 未开、字体小
```

2026-12-13 / 设备与 EFI 核对（Muse Mac 版配对后只读检查）/ ⚠️ / macOS 26.7.3（25G342）x86_64、MacBookPro16,1；/Volumes/EFI 已挂载，23 个 kext 齐（含 AMFIPass/PhxBringup/SimpleHDA），Kernel Add 27 项全启用，ACPI 4 项全启用，SMBIOS 四项已填（值不记录）；boot-args 无 -phxbringupoff，但也无 amfi 三项与 phxgfxoff=1，与仓库日常版有差异，csr-active-config 7f0b0000（仓库 7f080000）；OpenCanopy 已禁用。此检查不能证明 EFI 在内置盘或能脱离 U 盘启动。

2026-12-13 / nullarc 接管 / ✅ / boot-args 缺 amfi 三件套时 PhxAMDFB 武装后 WindowServer 在 CoreDisplay_CreateDisplayForCGXDisplayDevice 连崩 3 次、fail-safe 关接管重启（09:04、10:20、10:26 三次复现，重置 windowserver 显示配置无效）；恢复 `-amfipassbeta amfi=0x80 amfi_get_out_of_my_way=0x1` 并重新武装 phxboot-m2 + nvram phxfb-boot=1 后，10:34 boot panel:1、WindowServer pid 204 frames 3264、已武装下次 boot。教训：amfi 三件套是 nullarc 日常必需，不要去掉。
2026-12-13 / HiDPI 系统档位 / ❌ / PhxAMDFB 接管后系统设置仍只有 2880×1800 / 下一步 BetterDisplay 自定义缩放分辨率 1920×1200+1440×900（免费版可用，Apply 需管理员授权+重启）

## 10. EFI 配置审查（2026-12-13，对照本机硬件）

当前 config 与仓库版差异：boot-args 无 `phxgfxoff=1`（fork 休眠专用，官方版无效，不加）、
csr `7f0b0000`（比仓库多 unapproved kexts + executable policy override，PhxAccel AuxKC 可能依赖，不收紧）、
OpenCanopy 禁用+文本 picker（一致，保持）、Misc Boot Timeout 0（picker 无限等待，可改 3–5 秒）、
LauncherOption Short。

优化候选（按优先级，一次只改一处）：
1. 安全小改：Misc Boot Timeout 0 → 5，避免开机停在 picker。
2. 待验证再定：电池（15XA 的 SSDT-BAT/AC0 在 14XA 是否准）、USB 口（无 UTBMap，靠 SSDT-EC-USBX+XhciKick/Intx；Extras-14XA 的 UTBMap 是候选）、亮度键、声卡（alcid=21 冻结；DeviceProperties 里 layout-id 7 与 alcid 并存，alcid 优先，属冗余）。
3. 上游建议：nullarc 推荐加 SSDT-ALIB.aml 防 USB-C 电源事件 ACPI 卡死，本机 EFI 暂无，可评估添加。
4. BIOS：780M 报 512MB 显存，查 UMA Frame Buffer Size 能否调大（2GB/4GB），对 nullarc VRAM 池可能有帮助，改前记录原值。
5. 不要动：amfi 三件套（去掉必崩，见记录）、dk=0x8001、DisableLinkeditJettison、DummyPowerManagement+AMDRyzenCPUPM 组合。
6. 稳定后可选：去掉 phxdebug=1 减少日志；SecureBootModel/ScanPolicy 收紧收益低风险高，不建议。
2026-12-13 / HiDPI 切换 / ❌ / BetterDisplay 选 1440×900 后跳回 2880×1800 scale 1，亮度可调 / 下一步 fork scaled-modes 或虚拟屏镜像或保持原生调字体
2026-12-13 / HiDPI fork / ✅ / scaled-modes PhxAccel 编译替换后接管 panel:1，1920×1200 scale2 生效 / 观察稳定性，HDMI 仍需 hdmi-fb2
2026-12-13 / HiDPI fork 花屏 / ❌ / 1920×1200 实际画面平铺错位花屏，纠正上一条成功记录 / 回退官方 PhxAccel + 清 WindowServer 显示配置

## 11. 2026-12-13 实测日志（修复与问题）

### 已修复 / 已验证
- nullarc 接管失效：根源 boot-args 缺 amfi 三件套（01:03 被移除），09:04 起 WindowServer 连崩、fail-safe 退回固件帧缓冲；10:34 恢复三件套后 panel:1 接管成功，内建显示器 2880×1800@120Hz Metal 3。教训：amfi 三件套日常必需，勿删。
- 睡眠：`sudo pmset -a disablesleep 1` 已生效（SleepDisabled 1）。
- 电池：82% 充电中，15XA 的 SSDT-BAT/AC0 在 14XA 有效。
- 声卡：内建输出（扬声器）+ 内建麦克风设备存在，AppleALC 1.9.9 + SimpleHDA 1.0.2 已加载，alcid=21；实际出声未确认，DEV 未取。
- 蓝牙：已开。亮度：可调。
- BetterDisplay v5.3.3 已装；自定义缩放 1440×900 显示 HiDPI 可用、1920×1200 不可用，但官方 nullarc 只暴露原生模式，切换跳回 2880×1800。

### 未修复 / 问题
- HiDPI：切 QiRanChenk scaled-modes fork（只换 PhxAccel，e0e4287）后出现 2880/1920/1440 三档，1920×1200 逻辑 scale 2 但实际花屏（画面平铺错位，scaler 步长不对）。远程切不回原生，机器一度离线；用户决定暂不修复。回退路径：Recovery 删 WindowServer 显示配置重启回原生，或系统内跑桌面 revert-official.sh 恢复官方 PhxAccel（备份 nullarc-backup-20261213-155132）。回退 EFI 无效（PhxAccel 在系统 AuxKC、显示模式在 WindowServer 配置）。
- HDMI 外接：官方 nullarc 不支持，需 fork hdmi-fb2 + tools/hdmi，未做。
- YT6801 有线：DEXT 未装（/Library/DriverExtensions 空），安装包在 Downloads。
- WindowServer 14:04 崩溃一次致重启；稳定性待观察。
- 待验：扬声器出声、USB 口、亮度键、脱 U 盘启动、Windows 双启动、摄像头。

### 后续跟踪
- 持续跟踪社区 nullarc（luuumi-dev 上游、QiRanChenk fork 各分支）与 780M 黑苹果进展，重点：scaled-modes 花屏修复、hdmi-fb2、VCN 硬解、睡眠/休眠、官方 HiDPI 模式。
