# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Main Screen - Primary user interface
"""

import os
import sys
import threading
import time

# Compatibility imports
try:
	from Tools.Compatibility import is_python3, to_unicode, get_screen_resolution, safe_rmtree, safe_remove
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)
	get_screen_resolution = lambda: "HD"
	safe_rmtree = shutil.rmtree if os.path.exists else lambda x: None
	safe_remove = os.remove if os.path.exists else lambda x: None

try:
	if is_python3():
		import urllib.request as urllib2
		import ssl
	else:
		import urllib2
except ImportError:
	urllib2 = None

# Enigma2 imports
try:
	from enigma import eDVBDB, getDesktop
	from Screens.Screen import Screen
	from Components.Label import Label
	from Components.ActionMap import ActionMap
	from Components.MenuList import MenuList
	from Components.Button import Button
	from Components.ScrollBar import ScrollBar
	from Components.MessageBox import MessageBox
	from Plugins.Plugin import PluginDescriptor
except ImportError:
	print("[ChannelListManager] Running in development mode (Enigma2 not available)")

try:
	from Components.Logger import log_info, log_error
except ImportError:
	def log_info(msg): print("[INFO] {}".format(to_unicode(msg)))
	def log_error(msg): print("[ERROR] {}".format(to_unicode(msg)))

try:
	from Components.ChannelManager import ChannelManager, ChannelPackage
except ImportError:
	class ChannelManager: pass
	class ChannelPackage: pass

try:
	from Components.FavoritesManager import FavoritesManager
except ImportError:
	from Components.Favorites import FavoritesManager

try:
	from Components.BackupManager import BackupManager
except ImportError:
	from Components.BackupManager import BackupManager

try:
	from Components.Updater import UpdateChecker, PLUGIN_VERSION
except ImportError:
	PLUGIN_VERSION = "2.0.0"
	class UpdateChecker:
		def check_for_update(self):
			return {'update_available': False, 'version': PLUGIN_VERSION, 'message': 'No updates'}

# Channel sources configuration
CHANNEL_SOURCES = {
	"Emil Channel Motor": {
		"url": "https://github.com/emilnabil/channel-emil-nabil/raw/refs/heads/main/channels_backup_by_Emil-Nabil.tar.gz",
		"filename": "channels_backup_by_Emil-Nabil.tar.gz",
		"description": "Complete channel list by Emil Nabil - Motor settings and all satellites",
		"category": "Motor",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "EmilNabil"
	},
	"Abo Naser Motor": {
		"url": "https://github.com/emilnabil/channel-abo-naser/raw/refs/heads/main/channels_backup_by_abo-naser.tar.gz",
		"filename": "abo_naser.tar.gz",
		"description": "Abo Naser channel settings - Premium Arabic channels collection",
		"category": "Premium",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "AboNaser"
	},
	"Ahmed Mosaad Motor": {
		"url": "https://github.com/emilnabil/Channel-Omar2025/raw/refs/heads/main/channels_backup_Omar2025.tar.gz",
		"filename": "ahmed_mosaad.tar.gz",
		"description": "Ahmed Mosaad channel settings - Premium Arabic channels collection",
		"category": "Premium",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "AhmedMosaad"
	},
	"Ahmed Romeh Motor": {
		"url": "https://github.com/emilnabil/channel-romeh/raw/refs/heads/main/channels_backup_by-romeh.tar.gz",
		"filename": "ahmed_romeh.tar.gz",
		"description": "Ahmed Romeh bouquet package - HD and SD channel organization",
		"category": "HD",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "AhmedRomeh"
	},
	"Ahmed Tharwat Motor": {
		"url": "https://github.com/emilnabil/channel-ahmed-tharwat/raw/refs/heads/main/channels_backup_by-Ahmed-Tharwat-Aelnily.tar.gz",
		"filename": "ahmed_tharwat.tar.gz",
		"description": "Ahmed Tharwat channel settings - Premium Arabic channels collection",
		"category": "Premium",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "AhmedTharwat"
	},
	"Hazem Wahba Motor": {
		"url": "https://github.com/emilnabil/channel-hazem-wahba/raw/refs/heads/main/channels_hazem-wahba.tar.gz",
		"filename": "hazem_wahba.tar.gz",
		"description": "Hazem Wahba channel list - Sports and entertainment focus",
		"category": "Sports",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "HazemWahba"
	},
	"Khaled Ali Motor": {
		"url": "https://github.com/emilnabil/channel-khaled/raw/refs/heads/main/channels_backup-by-khaled.tar.gz",
		"filename": "khaled_ali.tar.gz",
		"description": "Khaled Ali full channel backup - Complete satellite package",
		"category": "Full",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "KhaledAli"
	},
	"Mohammed Goda Motor": {
		"url": "https://github.com/emilnabil/channel-mohamed-goda/raw/refs/heads/main/channels_backup_by-mohamed-goda.tar.gz",
		"filename": "mohammed_goda.tar.gz",
		"description": "Mohammed Goda settings - Cinema and movie channels organized",
		"category": "Movies",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "MohammedGoda"
	},
	"Mohammed Nasr Motor": {
		"url": "https://github.com/emilnabil/channel-mnasr/raw/refs/heads/main/channels_backup_mnasr.tar.gz",
		"filename": "mohammed_nasr.tar.gz",
		"description": "Mohammed Nasr channel bouquet - News and documentary focus",
		"category": "News",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "MohammedNasr"
	},
	"Sayed Refaey Motor": {
		"url": "https://github.com/emilnabil/channels-sayed-refaey/raw/refs/heads/main/channels_backup_by-sayed-refaey.tar.gz",
		"filename": "sayed_refaey.tar.gz",
		"description": "Sayed Refaey complete package - Entertainment and music channels",
		"category": "Entertainment",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "SayedRefaey"
	},
	"Tarek Ashry Motor": {
		"url": "https://github.com/emilnabil/channel-tarek-ashry/raw/refs/heads/main/channels_backup_by_tarek-ashry.tar.gz",
		"filename": "tarek_ashry.tar.gz",
		"description": "Tarek Ashry channel list - Kids and family oriented content",
		"category": "Family",
		"size_mb": 0,
		"cached_size": None,
		"language": "Arabic",
		"country": "Middle East",
		"provider": "TarekAshry"
	}
}

# HD Skin definition
HD_SKIN = """
<screen position="center,center" size="850,600" title="Channel List Manager" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="850,600" backgroundColor="#101010" />
	<widget name="menu" position="10,10" size="830,440" scrollbarMode="showOnDemand" itemHeight="50" />
	
	<eLabel position="10,460" size="430,40" backgroundColor="#333333" />
	<widget name="info" position="15,465" size="420,30" font="Regular;22" foregroundColor="#aaaaaa" halign="left" />
	
	<eLabel position="450,460" size="400,40" backgroundColor="#333333" />
	<widget name="category" position="455,465" size="390,25" font="Regular;20" foregroundColor="#ff8800" halign="left" />
	
	<widget name="status" position="10,510" size="830,35" font="Regular;24" foregroundColor="#ffffff" halign="center" />
	
	<widget name="version_info" position="710,515" size="140,25" font="Regular;16" foregroundColor="#888888" halign="center" />
	
	<eLabel cornerRadius="15" position="20,540" size="150,40" backgroundColor="#C11B17" transparent="0" />
	<widget name="cancel_button" position="25,545" size="140,30" font="Regular;22" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="190,540" size="150,40" backgroundColor="#347235" transparent="0" />
	<widget name="install_button" position="195,545" size="140,30" font="Regular;22" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="360,540" size="150,40" backgroundColor="#EAC117" transparent="0" />
	<widget name="favorites_button" position="365,545" size="140,30" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#EAC117" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="530,540" size="150,40" backgroundColor="#0049bbff" transparent="0" />
	<widget name="check_updates" position="535,545" size="140,30" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#0049bbff" backgroundColor="#000000" transparent="1" />
	
	<scrollbar "scrollbar" position="845,10" size="10,440" zPosition="5" />
</screen>
"""

# FHD Skin definition
FHD_SKIN = """
<screen position="center,center" size="1920,1080" title="Channel List Manager" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="1920,1080" backgroundColor="#101010" />
	<widget name="menu" position="20,20" size="1880,920" scrollbarMode="showOnDemand" itemHeight="100" />
	
	<eLabel position="20,980" size="860,80" backgroundColor="#333333" />
	<widget name="info" position="25,985" size="850,70" font="Regular;30" foregroundColor="#aaaaaa" halign="left" />
	
	<eLabel position="900,980" size="860,80" backgroundColor="#333333" />
	<widget name="category" position="905,985" size="850,70" font="Regular;28" foregroundColor="#ff8800" halign="left" />
	
	<widget name="status" position="20,1060" size="1880,70" font="Regular;40" foregroundColor="#ffffff" halign="center" />
	
	<widget name="version_info" position="1500,1070" size="260,50" font="Regular;26" foregroundColor="#888888" halign="center" />
	
	<eLabel cornerRadius="30" position="40,1100" size="320,80" backgroundColor="#C11B17" transparent="0" />
	<widget name="cancel_button" position="45,1105" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="380,1100" size="320,80" backgroundColor="#347235" transparent="0" />
	<widget name="install_button" position="385,1105" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="720,1100" size="320,80" backgroundColor="#EAC117" transparent="0" />
	<widget name="favorites_button" position="725,1105" size="310,70" font="Regular;28" halign="center" valign="center" zPosition="4" foregroundColor="#EAC117" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="1060,1100" size="320,80" backgroundColor="#0049bbff" transparent="0" />
	<widget name="check_updates" position="1065,1105" size="310,70" font="Regular;28" halign="center" valign="center" zPosition="4" foregroundColor="#0049bbff" backgroundColor="#000000" transparent="1" />
	
	<scrollbar "scrollbar" position="1890,20" size="20,920" zPosition="5" />
</screen>
"""

class ChannelListMainScreen(Screen):
	"""Main screen for Channel List Manager"""
	
	def __init__(self, session, **kwargs):
		"""Initialize main screen"""
		self.session = session
		self.menu_list = []
		self.loading_sizes = False
		self.selected_category = "All"
		
		# Select skin based on resolution
		screen_res = get_screen_resolution()
		self.skin = FHD_SKIN if screen_res == "FHD" else HD_SKIN
		
		Screen.__init__(self, session)
		
		# Initialize components
		self.channel_manager = ChannelManager()
		self.favorites_manager = FavoritesManager()
		self.update_checker = UpdateChecker()
		
		# Setup screen widgets
		self["menu"] = MenuList([])
		self["info"] = Label("")
		self["category"] = Label("")
		self["status"] = Label("Loading channel sources...")
		self["version_info"] = Label("v{}".format(PLUGIN_VERSION))
		self["cancel_button"] = Button("Cancel")
		self["install_button"] = Button("Install")
		self["favorites_button"] = Button("Favorites")
		self["check_updates"] = Button("Check Updates")
		self["scrollbar"] = ScrollBar("scrollbar")
		
		# Setup actions
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "NavigationActions", "DirectionActions"],
			{
				"ok": self.install,
				"cancel": self.close,
				"green": self.install,
				"red": self.close,
				"yellow": self.open_favorites,
				"blue": self.check_updates,
				"up": self.move_up,
				"down": self.move_down,
				"left": self.pageUp,
				"right": self.pageDown,
				"pageUp": self.pageUp,
				"pageDown": self.pageDown,
				"top": self.moveTop,
				"end": self.moveEnd,
			}, -1)
		
		self.onLayoutFinish.append(self.setup_menu)
	
	def setup_menu(self):
		"""Setup menu items"""
		categories = ["All", "Motor", "Premium", "HD", "Sports", "Full", "Movies", "News", "Entertainment", "Family"]
		self.category_list = categories
		
		self.update_category_list()
		self.load_sizes_background()
	
	def update_category_list(self):
		"""Update menu based on selected category"""
		self.menu_list = []
		for name, data in CHANNEL_SOURCES.items():
			if self.selected_category == "All" or data.get("category") == self.selected_category:
				self.menu_list.append((name, data))
		
		if self.menu_list:
			self["menu"].setList(self.menu_list)
		else:
			self["menu"].setList([("No channels in this category",)])
		
		self.update_info()
	
	def move_up(self):
		"""Move up in menu"""
		try:
			if hasattr(self["menu"], 'up'):
				self["menu"].up()
			elif hasattr(self["menu"], 'moveUp'):
				self["menu"].moveUp()
			elif hasattr(self["menu"].instance, 'moveUp'):
				self["menu"].instance.moveUp()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Move up error:", str(e))
	
	def move_down(self):
		"""Move down in menu"""
		try:
			if hasattr(self["menu"], 'down'):
				self["menu"].down()
			elif hasattr(self["menu"], 'moveDown'):
				self["menu"].moveDown()
			elif hasattr(self["menu"].instance, 'moveDown'):
				self["menu"].instance.moveDown()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Move down error:", str(e))
	
	def pageUp(self):
		"""Page up"""
		try:
			if hasattr(self["menu"], 'pageUp'):
				self["menu"].pageUp()
			elif hasattr(self["menu"].instance, 'pageUp'):
				self["menu"].instance.pageUp()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Page up error:", str(e))
	
	def pageDown(self):
		"""Page down"""
		try:
			if hasattr(self["menu"], 'pageDown'):
				self["menu"].pageDown()
			elif hasattr(self["menu"].instance, 'pageDown'):
				self["menu"].instance.pageDown()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Page down error:", str(e))
	
	def moveTop(self):
		"""Move to top"""
		try:
			if hasattr(self["menu"], 'moveTop'):
				self["menu"].moveTop()
			elif hasattr(self["menu"].instance, 'moveTop'):
				self["menu"].instance.moveTop()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Move top error:", str(e))
	
	def moveEnd(self):
		"""Move to end"""
		try:
			if hasattr(self["menu"], 'moveEnd'):
				self["menu"].moveEnd()
			elif hasattr(self["menu"].instance, 'moveEnd'):
				self["menu"].instance.moveEnd()
			self.update_info()
		except Exception as e:
			print("[ChannelListManager] Move end error:", str(e))
	
	def get_current_selection(self):
		"""Get current menu selection"""
		if self["menu"] and hasattr(self["menu"], 'getCurrent'):
			current = self["menu"].getCurrent()
			if isinstance(current, tuple):
				return current[1] if len(current) > 1 else None
			return current
		return None
	
	def update_info(self):
		"""Update info labels"""
		current = self.get_current_selection()
		if current and isinstance(current, dict):
			self["info"].setText(current.get("description", ""))
			self["category"].setText("Category: {}".format(current.get("category", "Unknown")))
		elif current:
			self["info"].setText("")
			self["category"].setText("Category: {}".format(self.selected_category))
	
	def load_sizes_background(self):
		"""Load file sizes in background"""
		if self.loading_sizes:
			return
		self.loading_sizes = True
		
		def _load():
			if urllib2 is None:
				return
			for name, data in CHANNEL_SOURCES.items():
				if data.get("cached_size") is None:
					try:
						ctx = None
						if is_python3():
							import ssl
							ctx = ssl.create_default_context()
							ctx.check_hostname = False
							ctx.verify_mode = ssl.CERT_NONE
						
						req = urllib2.Request(data["url"])
						req.add_header('User-Agent', 'Mozilla/5.0 (Enigma2 ChannelListManager)')
						response = urllib2.urlopen(req, timeout=10, context=ctx)
						total_size = response.headers.get('content-length')
						if total_size:
							data["cached_size"] = int(total_size) / (1024.0 * 1024.0)
						else:
							data["cached_size"] = 0
						response.close()
					except:
						data["cached_size"] = 0
			self.loading_sizes = False
		
		thread = threading.Thread(target=_load)
		thread.daemon = True
		thread.start()
	
	def install(self):
		"""Handle install action"""
		try:
			from Screens.ChannelInstallScreen import ChannelInstallScreen
			self.session.open(ChannelInstallScreen, sources=CHANNEL_SOURCES)
		except ImportError:
			self.session.open(MessageBox, "Installation screen not available", MessageBox.TYPE_ERROR)
	
	def open_favorites(self):
		"""Open favorites management screen"""
		try:
			from Screens.FavoritesScreen import FavoritesManagementScreen
			self.session.open(FavoritesManagementScreen, favorites_mgr=self.favorites_manager, sources=CHANNEL_SOURCES)
		except ImportError:
			self.session.open(MessageBox, "Favorites screen not available", MessageBox.TYPE_ERROR)
	
	def check_updates(self):
		"""Check for updates"""
		result = self.update_checker.check_for_update()
		if result.get('update_available'):
			msg = "New version available: {}\n\nChanges:\n{}".format(
				result.get('version', 'Unknown'),
				result.get('changes', 'No details available')
			)
			self.session.open(MessageBox, msg, MessageBox.TYPE_INFO)
		else:
			self.session.open(MessageBox, "You are running the latest version\n({})".format(PLUGIN_VERSION), MessageBox.TYPE_INFO)
	
	def close(self):
		"""Close screen"""
		Screen.close(self)
