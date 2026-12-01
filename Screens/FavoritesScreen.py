# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Favorites Screen - Manage user favorites
"""

import os
import sys

# Compatibility
try:
	from Tools.Compatibility import is_python3, to_unicode, get_screen_resolution
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)
	get_screen_resolution = lambda: "HD"

# Enigma2 imports
try:
	from enigma import eDVBDB
	from Screens.Screen import Screen
	from Components.Label import Label
	from Components.ActionMap import ActionMap
	from Components.MenuList import MenuList
	from Components.Button import Button
	from Components.ScrollBar import ScrollBar
	from Components.ListEntry import ListEntry
except ImportError:
	print("[ChannelListManager] Running in development mode")

try:
	from Components.Logger import log_info, log_error
except ImportError:
	def log_info(msg): print("[INFO] {}".format(to_unicode(msg)))
	def log_error(msg): print("[ERROR] {}".format(to_unicode(msg)))

try:
	from Components.FavoritesManager import FavoritesManager
except ImportError:
	from Components.Favorites import FavoritesManager

try:
	from enigma import iServiceInformationStub
except ImportError:
	iServiceInformationStub = None

# HD Skin
HD_SKIN = """
<screen position="center,center" size="850,600" title="Favorites" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="850,600" backgroundColor="#101010" />
	<widget name="menu" position="10,10" size="830,440" scrollbarMode="showOnDemand" itemHeight="50" />
	<widget name="status" position="10,460" size="830,40" font="Regular;24" foregroundColor="#ffffff" halign="center" />
	
	<eLabel cornerRadius="15" position="20,510" size="190,45" backgroundColor="#C11B17" transparent="0" />
	<widget name="remove_fav" position="25,515" size="180,35" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="220,510" size="190,45" backgroundColor="#347235" transparent="0" />
	<widget name="move_up" position="225,515" size="180,35" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="430,510" size="190,45" backgroundColor="#EAC117" transparent="0" />
	<widget name="move_down" position="435,515" size="180,35" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#EAC117" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="640,510" size="190,45" backgroundColor="#0049bbff" transparent="0" />
	<widget name="clear_all" position="645,515" size="180,35" font="Regular;18" halign="center" valign="center" zPosition="4" foregroundColor="#0049bbff" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="15" position="850,510" size="190,45" backgroundColor="#888888" transparent="0" />
	<widget name="done" position="855,515" size="180,35" font="Regular;20" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<scrollbar "scrollbar" position="845,10" size="10,440" zPosition="5" />
</screen>
"""

# FHD Skin
FHD_SKIN = """
<screen position="center,center" size="1920,1080" title="Favorites" backgroundColor="#101010">
	<eLabel position="0,0" zPosition="-10" size="1920,1080" backgroundColor="#101010" />
	<widget name="menu" position="20,20" size="1880,920" scrollbarMode="showOnDemand" itemHeight="100" />
	<widget name="status" position="20,980" size="1880,70" font="Regular;32" foregroundColor="#ffffff" halign="center" />
	
	<eLabel cornerRadius="30" position="40,1060" size="320,80" backgroundColor="#C11B17" transparent="0" />
	<widget name="remove_fav" position="45,1065" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="380,1060" size="320,80" backgroundColor="#347235" transparent="0" />
	<widget name="move_up" position="385,1065" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#00FF00" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="720,1060" size="320,80" backgroundColor="#EAC117" transparent="0" />
	<widget name="move_down" position="725,1065" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#EAC117" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="1060,1060" size="320,80" backgroundColor="#0049bbff" transparent="0" />
	<widget name="clear_all" position="1065,1065" size="310,70" font="Regular;28" halign="center" valign="center" zPosition="4" foregroundColor="#0049bbff" backgroundColor="#000000" transparent="1" />
	
	<eLabel cornerRadius="30" position="1400,1060" size="320,80" backgroundColor="#888888" transparent="0" />
	<widget name="done" position="1405,1065" size="310,70" font="Regular;36" halign="center" valign="center" zPosition="4" foregroundColor="#FFFFFF" backgroundColor="#000000" transparent="1" />
	
	<scrollbar "scrollbar" position="1890,20" size="20,920" zPosition="5" />
</screen>
"""

class FavoritesManagementScreen(Screen):
	"""Screen for managing favorites"""
	
	def __init__(self, session, favorites_mgr=None, sources=None, **kwargs):
		"""Initialize favorites screen"""
		self.session = session
		self.favorites_mgr = favorites_mgr or FavoritesManager()
		self.sources = sources or {}
		self.menu_list = []
		
		# Select skin
		screen_res = get_screen_resolution()
		self.skin = FHD_SKIN if screen_res == "FHD" else HD_SKIN
		
		Screen.__init__(self, session)
		
		# Setup widgets
		self["menu"] = MenuList([])
		self["status"] = Label("Favorites: {} items".format(self.favorites_mgr.get_favorite_count()))
		self["remove_fav"] = Button("Remove")
		self["move_up"] = Button("Move Up")
		self["move_down"] = Button("Move Down")
		self["clear_all"] = Button("Clear All")
		self["done"] = Button("Done")
		self["scrollbar"] = ScrollBar("scrollbar")
		
		# Setup actions
		self["actions"] = ActionMap(["OkCancelActions", "NavigationActions", "DirectionActions"],
			{
				"ok": self.toggle_select,
				"cancel": self.close,
				"up": self.move_up_key,
				"down": self.move_down_key,
				"green": self.remove_selected,
				"red": self.close,
				"yellow": self.clear_all_favorites,
				"blue": self.refresh,
			}, -1)
		
		self.onLayoutFinish.append(self.refresh)
	
	def refresh(self):
		"""Refresh the favorites list"""
		favorites = self.favorites_mgr.get_favorites()
		self.menu_list = []
		
		for fav in favorites:
			name = fav.get('name', '')
			desc = fav.get('description', '')
			category = fav.get('category', '')
			entry_text = "{} [{}]".format(name, category) if category else name
			if desc:
				entry_text = "{}".format(entry_text)
			self.menu_list.append((fav, entry_text))
		
		if self.menu_list:
			self["menu"].setList(self.menu_list)
		else:
			self["menu"].setList([("No favorites yet",)])
		
		self["status"].setText("Favorites: {} items".format(self.favorites_mgr.get_favorite_count()))
	
	def move_up_key(self):
		"""Move up in favorites"""
		try:
			if hasattr(self["menu"], 'up'):
				self["menu"].up()
			elif hasattr(self["menu"], 'moveUp'):
				self["menu"].moveUp()
			elif hasattr(self["menu"].instance, 'moveUp'):
				self["menu"].instance.moveUp()
		except:
			pass
	
	def move_down_key(self):
		"""Move down in favorites"""
		try:
			if hasattr(self["menu"], 'down'):
				self["menu"].down()
			elif hasattr(self["menu"], 'moveDown'):
				self["menu"].moveDown()
			elif hasattr(self["menu"].instance, 'moveDown'):
				self["menu"].instance.moveDown()
		except:
			pass
	
	def toggle_select(self):
		"""Toggle item selection"""
		self.refresh()
	
	def remove_selected(self):
		"""Remove selected favorite"""
		current = self["menu"].getCurrent()
		if current and isinstance(current, tuple):
			fav = current[0]
			if fav and fav.get('url'):
				self.favorites_mgr.remove_favorite(fav['url'])
				self.refresh()
				if hasattr(self, 'session'):
					self.session.open(MessageBox, "Removed from favorites", MessageBox.TYPE_INFO)
	
	def clear_all_favorites(self):
		"""Clear all favorites with confirmation"""
		try:
			from Screens.MessageBox import MessageBox
			self.session.openWithCallback(self._clear_all_callback, MessageBox, 
				"Remove all favorites?", MessageBox.TYPE_YESNO)
		except:
			self._clear_all_callback(False)
	
	def _clear_all_callback(self, answer):
		"""Handle clear all confirmation"""
		if answer:
			self.favorites_mgr.clear_favorites()
			self.refresh()
	
	def refresh(self):
		"""Refresh favorites display"""
		favorites = self.favorites_mgr.get_favorites()
		self.menu_list = []
		
		for fav in favorites:
			name = fav.get('name', '')
			category = fav.get('category', '')
			entry_text = "{}".format(name)
			if category:
				entry_text = "[{}] {}".format(category, entry_text)
			self.menu_list.append((fav, entry_text))
		
		if self.menu_list:
			self["menu"].setList(self.menu_list)
		else:
			self["menu"].setList([("No favorites yet",)])
		
		self["status"].setText("Favorites: {} items (Use Green to remove)".format(self.favorites_mgr.get_favorite_count()))
