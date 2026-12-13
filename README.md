# Dolphin Link

Create hard links and symbolic links from Dolphin’s right-click menu.

1. Right-click a local file and choose **Pick source**.
2. Open the destination folder and right-click empty space, or right-click the folder itself.
3. Choose **Link as → Hardlink** or **Link as → Symlink**.

Both actions keep the original filename and refuse to overwrite an existing entry. A hard link gives the same file a second name on the same mounted filesystem. A symlink stores the source’s absolute path and can cross filesystems.

## Compatibility

Developed on CachyOS (Arch Linux) with KDE Plasma 6. The installer and menu actions were tested with KDE Frameworks 6.32. Other Linux distributions should work with a native Dolphin installation, [KDE Frameworks 5.85 or newer](https://develop.kde.org/docs/apps/dolphin/service-menus/), KDialog and Python 3. No third-party Python packages are required.

## Install

Install Dolphin and KDialog from your distribution’s package manager. Run these commands as your desktop user with your preferred Python environment active.

```sh
git clone https://github.com/PeterCastler/dolphin-link.git
cd dolphin-link
python3 install.py
```

The installer copies the helper and both menus into your user data directory (normally `~/.local/share`). You can move or delete the checkout. Keep the Python interpreter you used to install it, or rerun the installer with a new one.

For development with Conda, run `conda create -n dlink -c conda-forge python=3.12` and `conda activate dlink` before installation.
