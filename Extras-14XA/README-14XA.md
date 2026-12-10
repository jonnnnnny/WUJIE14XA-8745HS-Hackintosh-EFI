# Extras-14XA — 14XA 备选文件（默认不启用）

这里是 1 号仓库 mzhsy1/WUJIE14XA-Tahoe-EFI 的 14XA 文件，
只在 3 号仓库（15XA 底子）出问题时才试，不要一上来就全换上。

```
SSDT-CPUR.aml        14XA：给 16 个固件处理器 UID 补 legacy CPU 对象
SSDT-EC-USBX.aml     14XA：Darwin 下 EC（PCI0.SBRG）+ USB 供电
SSDT-WJ14PWR.aml     14XA：只在 Darwin 下隐藏 BAT0 / AC0（作者做诊断时故意关掉电量显示，启用后电量不显示，不要把它当修电池的办法；想恢复电量显示用主 EFI 的 SSDT-BAT-WUJIE / SSDT-AC0-WUJIE + SMCBatteryManager）
UTBMap.kext          14XA 的 USB 端口映射（配 USBToolBox 用）
acpi-source-14xa/    上面 3 个 SSDT 的源码（.dsl）
HiDPI/               一键 HiDPI 脚本（原作者 bbbbrt，MIT），按本机实际分辨率开 HiDPI
```

## 怎么试（一次只换一样）

1. 先用主 EFI（`EFI/`，15XA 底子）试启动，能进安装器就不要动这里。
2. 如果 EC / USB 出问题，再试 `SSDT-CPUR.aml` / `SSDT-EC-USBX.aml`（见第 3 条）。
   电池读数出问题不要试 `SSDT-WJ14PWR.aml`：它是把 BAT0 / AC0 隐藏掉的诊断配置，
   启用后电量只会不显示，不会修好。电池要走主 EFI 的
   `SSDT-BAT-WUJIE.aml` / `SSDT-AC0-WUJIE.aml` + `SMCBatteryManager.kext`，
   不要两套电池 SSDT 同时启用。
3. `SSDT-CPUR.aml` / `SSDT-EC-USBX.aml` 同理：和 15XA 的 `SSDT-PLUG-ALT.aml` /
   `SSDT-EC-USBX-WUJIE.aml` 功能重叠，换的时候成对换，不要叠加。
4. `UTBMap.kext` 要配 `USBToolBox.kext` 一起用，主 EFI 里没有 USBToolBox，
   单独加 UTBMap 是没用的。

## 不要从 1 号仓库抄的东西

1 号仓库那台是 Intel AX200 无线网卡，它的 `ForbiddenItlwm.kext` /
`IntelBluetoothFirmware.kext` / `BTLEAdvFixup.kext` 是给 AX200 用的，
你这台是 MT7922，用主 EFI 里的 `AirportMtkWlan.kext` + `SimpleMtkBtFw/Patcher`，
不要混装。
