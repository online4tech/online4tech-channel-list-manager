# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Channel List Manager - Main Plugin Module
"""

import os
import sys

# Get plugin directory
PLUGIN_PATH = os.path.dirname(os.path.abspath(__file__))

# Add plugin to path for imports
if PLUGIN_PATH not in sys.path:
	sys.path.insert(0, PLUGIN_PATH)

# Import compatibility module
try:
	from Tools.Compatibility import *
except ImportError:
	pass

# Enigma2 imports with compatibility
try:
	from enigma import eDVBDB, eServiceFactory, iServiceInformationStub
except ImportError:
	print("[ChannelListManager] Warning: Enigma2 modules not available (development mode)")

from Plugins.Plugin import PluginDescriptor
from Screens.Screen import Screen

# Import main screen
try:
	from Screens.MainScreen import ChannelListMainScreen
except ImportError:
	from Screens.ChannelListScreen import ChannelListScreen as ChannelListMainScreen

# Plugin metadata
PLUGIN_VERSION = "2.0.0"
PLUGIN_NAME = "Channel List Manager"
PLUGIN_DESC = "Download, manage and update channel lists and bouquets"
PLUGIN_AUTHOR = "Channel List Manager Team"

# Plugin configuration
from Components.config import ConfigSubsection, ConfigYesNo, ConfigSelection, ConfigText, ConfigInteger, ConfigMotion, configfile, config

config.plugins.channellistmanager = ConfigSubsection()
config.plugins.channellistmanager.auto_update_check = ConfigYesNo(default=False)
config.plugins.channellistmanager.show_progress = ConfigYesNo(default=True)
config.plugins.channellistmanager.max_backups = ConfigInteger(default=5, range=(1, 20))
config.plugins.channellistmanager.backup_location = ConfigSelection(default="/tmp", choices=[
	("/tmp", "System /tmp"),
	("/etc/enigma2", "Enigma2 Config"),
	("/storage", "External Storage")
])
config.plugins.channellistmanager.default_language = ConfigSelection(default="en", choices=[
	("en", "English"),
	("ar", "Arabic")
])
config.plugins.channellistmanager.theme = ConfigSelection(default="auto", choices=[
	("auto", "Auto (Detect)"),
	("hd", "HD"),
	("fhd", "FHD")
])

def main(session, **kwargs):
	"""Main plugin entry point"""
	try:
		session.open(ChannelListMainScreen)
	except Exception as e:
		print("[ChannelListManager] Error opening main screen: {}".format(str(e)))
		from Screens.MessageBox import MessageBox
		session.open(MessageBox, "Error opening plugin: {}".format(str(e)), MessageBox.TYPE_ERROR)

def Plugins(**kwargs):
	"""Plugin descriptor - required by Enigma2"""
	return PluginDescriptor(
		name=PLUGIN_NAME,
		description=PLUGIN_DESC,
		where=PluginDescriptor.WHERE_PLUGINMENU,
		icon="plugin.png",
		fnc=main,
		version=PLUGIN_VERSION
	)

print("[ChannelListManager] Plugin module loaded successfully")
