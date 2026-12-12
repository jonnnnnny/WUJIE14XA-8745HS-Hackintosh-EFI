# 给其他 Agent 的提示词：检查硬件环境 + 写入安装 U 盘

> 用法：把下面 `--- 提示词开始 ---` 到 `--- 提示词结束 ---` 整段复制，
> 发给在无界14XA 本机 Windows 上能执行命令的 Agent。
> 本文档只做两件事：**只读检查硬件** 和 **把安装文件写到 U 盘**。
> 不装 macOS、不抹内置硬盘、不改 Windows 的 EFI 分区。

--- 提示词开始 ---

你要在我的机械革命无界14XA（Windows 11）上完成两件事：
1. 只读检查硬件环境，确认和下面基准一致；
2. 制作 macOS Tahoe 在线恢复安装 U 盘。

只做这两件。**不要安装 macOS，不要抹除/格式化任何内置硬盘，
不要修改 Windows 盘的 EFI 分区，不要把生成的三码提交到 GitHub 或发到公开渠道。**
任何一步对不上、认不清盘、要格式化时，先停下来问我，不要猜。

## 已知基准（2026-11-28 实拍硬件信息，检查时逐项对照）

| 部件 | 应为 |
|---|---|
| 机型 / 主板 | MECHREVO WUJIE14XA / WUJIE14-GX4HRXL |
| CPU | AMD Ryzen 7 8745HS w/ Radeon 780M，8 核 |
| 内存 | 32GB DDR5 5600 |
| 内置盘 | 两块 1TB NVMe：CT1000P3PSSD8 + 致态 TiPlus7100 |
| 声卡 | Senary Audio（Conexant/Senary，VEN_14F1，DEV 待确认） |
| 无线 | MediaTek MT7922 Wi-Fi 6E |
| 有线 | Motorcomm YT6801 千兆 |
| EFI 仓库 | https://github.com/jonnnnnny/WUJIE14XA-8745HS-Hackintosh-EFI |
| 目标系统 | macOS Tahoe 26.7.3，OpenCore 1.0.8，SMBIOS MacBookPro16,1 |

## 阶段 1：只读检查（不改任何设置）

在 PowerShell 里逐条跑，把原始输出记进报告，不要只给结论：

```powershell
Get-CimInstance Win32_ComputerSystem | Format-List Model,Manufacturer,TotalPhysicalMemory
Get-CimInstance Win32_BaseBoard | Format-List Product,Manufacturer,Version
Get-CimInstance Win32_Processor | Format-List Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_VideoController | Format-List Name,DriverVersion
Get-CimInstance Win32_BIOS | Format-List SMBIOSBIOSVersion,ReleaseDate
Confirm-SecureBootUEFI
py --version
git --version
```

声卡硬件 ID（最关键的一项，只读）：

```powershell
Get-PnpDevice -Class MEDIA | ForEach-Object {
  $_.FriendlyName
  (Get-PnpDeviceProperty -InstanceId $_.InstanceId -KeyName 'DEVPKEY_Device_HardwareIds').Data
}
```

记录 `VEN_14F1&DEV_` 后四位和 `SUBSYS_` 那串。
**声卡规则：DEV 没确认前不要改 alcid。** 当前 EFI 里 `alcid=21` 冻结：
DEV=1F87 时保持 21；DEV 是其他值或没有 VEN_14F1 时也保持不动、
在报告里写明“声卡先按不工作处理”，不要挨个试 layout-id。

网卡和 MAC（ROM 要用有线网卡 MAC，不要用 Wi-Fi 的随机私有地址）：

```powershell
Get-NetAdapter | Format-Table Name,InterfaceDescription,MacAddress,Status,LinkSpeed
```

磁盘（认清三块盘：Windows 盘 / 目标盘 / U 盘）：

```powershell
Get-Disk | Format-Table Number,FriendlyName,SerialNumber,BusType,PartitionStyle,Size,IsBoot,IsSystem
Get-Partition | Format-Table DiskNumber,PartitionNumber,DriveLetter,Type,Size
Get-Volume | Format-Table DriveLetter,FileSystemLabel,FileSystem,Size,SizeRemaining,DriveType
```

判定门槛，任一不满足就停下来问我：
- CPU 不是 8745HS、主板不是 WUJIE14-GX4HRXL、无线不是 MT7922 → 停，这份 EFI 不适用。
- 两块内置 NVMe 认不清哪块是 Windows（IsBoot/IsSystem、盘号、型号、序列号对不上）→ 停。
- `Confirm-SecureBootUEFI` 为 True → 只报告，不要自己改 BIOS，告诉我进 BIOS 关 Secure Boot。
- 没有 Python 3 或 git → 停，告诉我缺什么，不要装来源不明的软件。

## 阶段 2：准备 EFI 和镜像（在普通文件夹里做，不碰内置盘分区）

```powershell
git clone https://github.com/jonnnnnny/WUJIE14XA-8745HS-Hackintosh-EFI.git
cd WUJIE14XA-8745HS-Hackintosh-EFI
py assemble-efi.py
py assemble-efi.py --verify-only
py download-tahoe-image.py
py download-tahoe-image.py --check-only
```

要求：
- `assemble-efi.py` 必须打印 3 个 kext 下载/跳过记录和
  `validate: config.plist references all present`；
  `--verify-only` 三项都 OK。哈希对不上就停，不要手动找别的来源替换。
- `download-tahoe-image.py` 下的是在线恢复镜像（约 917MB），
  成功标志是 `com.apple.recovery.boot/BaseSystem.dmg` 和
  `BaseSystem.chunklist` 都存在，记下脚本打印的大小和 SHA-256。
- 如果苹果服务器回 `HTTP Error 403`：先关 VPN/代理、确认系统时间正确、重试一次；
  还 403 就停下来报告，不要换第三方镜像、不要下所谓“黑苹果安装版”。
- 不要从 mzhsy1 的 14XA 仓库抄 Intel AX200 的无线驱动
  （ForbiddenItlwm / IntelBluetoothFirmware），这台是 MT7922。
- 不要启用 `Extras-14XA/SSDT-WJ14PWR.aml`，它是故意隐藏电池的诊断配置。

## 阶段 3：填三码（只填 U 盘那份，本地保存）

1. 先备份原始 `EFI/OC/config.plist` 为 `config.plist.orig`（留在本地，不要提交）。
2. 用 GenSMBIOS 或 macserial 生成 MacBookPro16,1 的一组新三码，
   填 `PlatformInfo > Generic` 的 SystemSerialNumber / MLB / SystemUUID，
   ROM 填阶段 1 查到的 YT6801 有线 MAC（6 字节）。
3. 不要用其他机器的三码，不要把三码写进报告全文、不要提交 GitHub；
   报告里只写“三码已填，ROM 为 YT6801 MAC”即可。
4. 改完确认 config.plist 能被解析（Python plistlib 或 ocvalidate），
   `EFI/BOOT/BOOTx64.efi`、`EFI/OC/OpenCore.efi` 都在。

## 阶段 4：安装阶段 boot-args（只改 U 盘那份 config）

在 `boot-args` 里加上 `-phxbringupoff`，
去掉 `amfi=0x80 amfi_get_out_of_my_way=0x1 -amfipassbeta`，其余不动。
原值是：
`keepsyms=1 ipc_control_port_options=0 -nohe -amfipassbeta amfi=0x80 amfi_get_out_of_my_way=0x1 phxdebug=1 alcid=21 ryzenidle=1 dk=0x8001 phxkick=0 wujiexhci=1 phxgfxoff=1 phxfb2=1 phxfb3=1`
在报告里记下改前/改后两串，并注明：进系统后要恢复原值（去掉 -phxbringupoff、
加回 amfi 三项）才能装 nullarc 显卡驱动。

## 阶段 5：写入 U 盘（唯一允许格式化的盘）

先把下面四项报给我，等我明确回复“格式化这个 U 盘”再执行格式化：
U 盘的 Disk Number、FriendlyName、SerialNumber、容量、当前盘符。
确认它 BusType 是 USB、容量 16GB 以上、不是任何内置 NVMe。

我确认后：
1. 把 U 盘格成 FAT32、GUID 分区表（单分区即可，卷标建议 TAHOE）。
   格式化命令执行前再次核对 Disk Number 和序列号与刚才报告一致。
2. 把仓库的 `EFI/` 整个文件夹和下载好的 `com.apple.recovery.boot/`
   整个文件夹拷到 U 盘根目录。最终结构必须是：

   ```
   U盘根目录/
     EFI/BOOT/BOOTx64.efi
     EFI/OC/OpenCore.efi
     EFI/OC/config.plist
     EFI/OC/Kexts/（23 个 kext 文件夹：原 20 个 + 补的 3 个）
     com.apple.recovery.boot/BaseSystem.dmg
     com.apple.recovery.boot/BaseSystem.chunklist
   ```

3. 拷完逐项核对并记进报告：
   - `EFI/OC/Kexts/` 里有 PhxBringup.kext、AMFIPass.kext、SimpleHDA.kext；
   - U 盘上 config.plist 的 boot-args 是阶段 4 改后的版本、三码非空；
   - BaseSystem.dmg 大小和 SHA-256 与阶段 2 记录一致；
   - U 盘剩余空间正常，安全弹出 U 盘。

## 阶段 6：报告（按这个模板回我，不要省略原始输出）

```
硬件对照：机型/主板/CPU/内存/无线/有线 逐项 是否与基准一致
声卡：VEN_14F1&DEV_xxxx，SUBSYS_xxxx，alcid 保持 21（未改）
Secure Boot：True/False，BIOS 版本：
磁盘识别：Windows 盘=Disk N 型号 序列号；目标盘=Disk N 型号 序列号；U 盘=Disk N 型号 序列号 容量
脚本结果：assemble-efi.py 输出摘要；download-tahoe-image.py 输出摘要（含 BaseSystem.dmg 大小+SHA-256）
三码：已填/未填，ROM 来源 YT6801 MAC（不写三码原文）
boot-args：改前串 / 改后串
U 盘核对：目录结构、23 个 kext、config 可解析、已安全弹出
未做/待我手动：关 Secure Boot（如需）、开机启动菜单选 U 盘 UEFI 项、
  进安装器后联网（恢复环境只能用 MT7922 Wi-Fi，有线 YT6801 进系统后才装驱动）、
  抹目标盘装系统（不在本次任务内）
异常：任何对不上、403、哈希不一致，原文贴出
```

## 红线（违反任意一条立即停）

- 不格式化、不抹除任何内置 NVMe，不改 Windows 盘的 EFI 分区。
- 认不清盘就不格式化；格式化前必须得到我对具体 U 盘的明确确认。
- 不换镜像来源、不下第三方“黑苹果安装版”、不用 IPSW。
- 不改 alcid、不启用 SSDT-WJ14PWR、不混装 Intel 无线驱动。
- 三码不外发、不提交 GitHub；报告不写三码原文。
- 一次只改一处；出问题先停、贴原始报错，不要连改好几处碰运气。

--- 提示词结束 ---

## 附：为什么这样分工

- 检查和写 U 盘是可逆的，装系统抹盘不可逆，所以提示词把任务边界切在
  “U 盘做好并核对完”为止，抹目标盘那步留给本人当场确认。
- 声卡 DEV 是当前唯一没定的硬件项，提示词要求其他 Agent 只采集、不定版，
  alcid 继续冻结在 21。
- 在线恢复镜像进安装器后还要联网，恢复环境里有线 YT6801 用不了，
  只能指望 MT7922 Wi-Fi；这条在报告模板里单独列了，避免装到一半才发现没网。
