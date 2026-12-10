# 缺的 3 个 kext

`EFI/OC/config.plist` 的 Kernel Add 里引用了 27 项，其中 3 个 kext
因许可证原因上游仓库里没有，本仓库也没有。请先补齐，再拿去启动，
否则 OpenCore 会报缺 kext。

## 推荐：跑脚本自动下载（方法照 1 号仓库 mzhsy1 的 assemble-efi.py）

```bash
python3 assemble-efi.py
```

脚本只做三件事：按 `components.json` 里记的上游地址下载 ZIP、
先验整个 ZIP 的 SHA-256、再逐文件验 `Contents/Info.plist` 和
`Contents/MacOS/` 二进制的 SHA-256，通过了才写进 `EFI/OC/Kexts/`，
最后对照 `config.plist` 核对 27 项引用都已齐全。
已存在且哈希对的 kext 会跳过，不会重复下载。

其他用法：

```bash
python3 assemble-efi.py --verify-only   # 只检查 3 个 kext 在不在、哈希对不对，不下载
python3 assemble-efi.py --force         # 已存在也重新下载一遍
python3 assemble-efi.py --zip WUJIE14XA-8745HS-EFI-complete.zip
                                        # 补齐后把整个仓库打成一个 ZIP，拷到 U 盘用
```

3 个 ZIP 的 SHA-256 已在 2026-12-10 实测下载核对过，
见 `components.json`（PhxBringup、AMFIPass 取自 mzhsy1 的 components.json
并逐项复验；SimpleHDA 1.0.2 是当天从官方 Releases 直下后算的，
包内自带 SHA256.json 的两项也逐一对上了）。

## 手动下载（不用脚本时按这张表来）

| kext | 版本 | 去哪里下 | 放哪里 |
|---|---|---|---|
| `PhxBringup.kext` | 0.4.0-alpha | luuumi-dev/nullarc → Releases → `nullarc-v0.4.0-alpha.zip` 里的 `EFI/OC/Kexts/` | `EFI/OC/Kexts/PhxBringup.kext` |
| `AMFIPass.kext` | 1.4.1 | Dortania OpenCore-Legacy-Patcher 仓库 → `payloads/Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip`（独立仓库 dhinakg/acidanthera 已 404，2026-12-03 复核） | `EFI/OC/Kexts/AMFIPass.kext` |
| `SimpleHDA.kext` | 1.0.2 | laobamac/SimpleHDA → Releases → v1.0.2 RELEASE 包（支持 Tahoe 26；1.0.3 为开发预发布不用） | `EFI/OC/Kexts/SimpleHDA.kext` |

链接（以仓库 Releases 页为准，不要用第三方转载）：

- PhxBringup：https://github.com/luuumi-dev/nullarc/releases/tag/v0.4.0-alpha
- AMFIPass：https://github.com/dortania/OpenCore-Legacy-Patcher/blob/main/payloads/Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip （页面点 Download raw file）
- SimpleHDA：https://github.com/laobamac/SimpleHDA/releases

放完核对：`EFI/OC/Kexts/` 里应该出现上面 3 个文件夹，且每个文件夹里有
`Contents/Info.plist` 和 `Contents/MacOS/<同名二进制>`。

注意：

- `PhxBringup.kext` 只是 EFI 部分。进系统后还要按 nullarc 官方 `docs/INSTALL.md`
  装 PhxAccel 等用户态组件（一般是 `sudo ./install.sh --windowserver`，装完重启两次），
  否则只有引导、没有 GPU 加速。
- `phxgfxoff=1`、`phxfb2=1`、`phxfb3=1` 只有用 QiRanChenk/nullarc fork 才有效，
  用官方 0.4.0 时这三个参数无效果，见 GUIDE.md 第 5 节。
- 有线网卡 YT6801 不在这里，它是系统内安装的 DEXT（MiniYv/yt6801-for-macOS），
  不要把它当 kext 放进 EFI。
