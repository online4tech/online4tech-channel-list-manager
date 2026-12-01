# Channel List Manager Plugin for Enigma2

Version 2.0.0

## Overview

Channel List Manager is a comprehensive plugin for Enigma2-based receivers that allows you to download, manage, install, and update channel lists and bouquets from remote sources.

## Features

- Download channel lists from remote servers
- Update channel lists directly from the plugin
- Display all available channel packages/bouquets
- Categorize channel lists by category (Motor, Premium, HD, Sports, etc.)
- One-click installation of selected channel packages
- Favorites system for quick access
- Automatic backup of current settings before installation
- Restore backups when needed
- Automatic update checker
- Display package version, changelog, and release date
- Multi-language support (English, Arabic)
- Modern UI with HD and Full HD support
- Error handling and logging system
- Status messages and progress indicators
- Automatic cleanup of temporary files
- Plugin self-update support

## Supported Images

This plugin is designed to work across multiple Enigma2-based images:

- OpenATV
- OpenPLI
- OpenVision
- BlackHole
- OpenSPA
- OpenHDF
- Egami
- PurE2
- All other Enigma2-based distributions

## Installation

### Method 1: Manual Installation

1. Download the .ipk file to your receiver
2. Install via package manager:
   ```bash
   opkg install enigma2-plugin-channellistmanager_2.0.0_all.ipk
   ```

### Method 2: Copy Files

1. Copy the plugin folder to your Enigma2 plugins directory:
   ```bash
   cp -r plugin /etc/enigma2/plugins/ChannelListManager/
   ```

2. Restart Enigma2

## Plugin Structure

```
ChannelListManager/
├── plugin.py              # Main plugin entry point
├── __init__.py            # Plugin initialization
├── Screens/
│   ├── MainScreen.py      # Main dashboard screen
│   ├── ChannelInstallScreen.py  # Installation screen
│   └── FavoritesScreen.py # Favorites management screen
├── Components/
│   ├── ChannelManager.py  # Channel operations manager
│   ├── Downloader.py      # File download handler
│   ├── Updater.py         # Update checker
│   ├── Favorites.py       # Favorites management
│   ├── BackupManager.py   # Backup/restore operations
│   └── Logger.py          # Logging system
├── Tools/
│   ├── Compatibility.py   # Python 2/3 and image compatibility
│   └── Utilities.py       # General utility functions
├── locale/
│   ├── en/LC_MESSAGES/    # English translations
│   └── ar/LC_MESSAGES/    # Arabic translations
├── assets/
│   └── icons/             # Plugin icons
└── skins/
    ├── HD/                # HD skin files
    │   ├── skin.xml
    │   └── plugin.png
    └── FHD/               # Full HD skin files
        ├── skin.xml
        └── plugin.png
```

## Available Channel Sources

The plugin includes the following channel sources:

1. **Emil Channel Motor** - Complete channel list by Emil Nabil
2. **Abo Naser Motor** - Premium Arabic channels collection
3. **Ahmed Mosaad Motor** - Premium Arabic channels collection
4. **Ahmed Romeh Motor** - HD and SD channel organization
5. **Ahmed Tharwat Motor** - Premium Arabic channels collection
6. **Hazem Wahba Motor** - Sports and entertainment focus
7. **Khaled Ali Motor** - Full satellite package
8. **Mohammed Goda Motor** - Cinema and movie channels
9. **Mohammed Nasr Motor** - News and documentary focus
10. **Sayed Refaey Motor** - Entertainment and music channels
11. **Tarek Ashry Motor** - Kids and family content

## Usage

### Installing a Channel Package

1. From the main screen, select a channel package from the list
2. Press GREEN button or OK to install
3. Confirm the installation warning
4. Wait for download and extraction
5. The plugin will automatically reload channels

### Managing Favorites

1. Press YELLOW button or navigate to Favorites screen
2. Add packages to favorites for quick access
3. Use UP/DOWN to reorder favorites
4. Press GREEN to remove selected favorite
5. Press BLUE to clear all favorites

### Checking for Updates

1. Press BLUE button on main screen
2. Or navigate to Check Updates button
3. Plugin will check for new versions and display changes

### Settings

1. Press YELLOW button on main screen
2. Access configuration options:
   - Auto update at startup
   - Show notifications
   - Auto restart after install
   - Default source for quick update

## Compatibility

### Python 2.7 and Python 3.x

The plugin includes a comprehensive compatibility layer that works with both Python 2.7 and Python 3.x. This ensures maximum compatibility across different Enigma2 image versions.

### Image Detection

The plugin automatically detects the Enigma2 image type and adjusts its behavior accordingly. This ensures proper operation on:

- OpenATV, OpenPLI, OpenVision
- BlackHole, OpenSPA, OpenHDF
- Egami, PurE2 and other images

### Screen Resolution

The plugin automatically detects screen resolution and loads the appropriate skin:

- HD (720x576, 1024x576, 1280x720)
- FHD (1920x1080)

## Building the IPK Package

To create an installation package:

```bash
# Create the ipk structure
mkdir -p /tmp/enigma2-plugin-channellistmanager_2.0.0_all/CONTROL
mkdir -p /tmp/enigma2-plugin-channellistmanager_2.0.0_all/usr/lib/enigma2/python/Plugins/Extensions/ChannelListManager

# Copy files
cp -r plugin/* /tmp/enigma2-plugin-channellistmanager_2.0.0_all/usr/lib/enigma2/python/Plugins/Extensions/ChannelListManager/

# Create control file
cat > /tmp/enigma2-plugin-channellistmanager_2.0.0_all/CONTROL/control << EOF
Package: enigma2-plugin-channellistmanager
Version: 2.0.0
Architecture: all
Maintainer: Channel List Manager Team
Section: unknown
Priority: optional
Depends: enigma2
Description: Download, manage and update channel lists and bouquets
EOF

# Create ipk
cd /tmp/enigma2-plugin-channellistmanager_2.0.0_all
ipk-build . ../enigma2-plugin-channellistmanager_2.0.0_all.ipk
```

## Developer Notes

### File Locations

- Plugin files: `/usr/lib/enigma2/python/Plugins/Extensions/ChannelListManager/`
- Settings backup: `/etc/enigma2/backups/`
- Channel files: `/etc/enigma2/`

### Remote Sources

The plugin connects to GitHub raw content URLs to download channel packages. Each package is a tar.gz archive containing:

- lamedb or database files
- Bouquet files (.tv, .radio)
- userbouquet files
- Optional: satellites.xml

### Update URL Format

Update checks connect to:
```
https://raw.githubusercontent.com/emilnabil/channel-list-manager-updates/main/version.json
```

Expected response format:
```json
{
    "version": "2.0.0",
    "changes": "Bug fixes and improvements",
    "download_url": "https://example.com/plugin_2.0.0.ipk",
    "release_date": "2026-12-01"
}
```

## License

This plugin is licensed under the GNU General Public License v3 (GPLv3).

## Contributing

Contributions are welcome! Please submit issues and pull requests on the project repository.

## Support

For issues and support, please contact:
- GitHub: https://github.com/emilnabil/channel-list-manager
