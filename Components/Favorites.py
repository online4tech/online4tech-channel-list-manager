# -*- coding: UTF-8 -*-
from __future__ import print_function
"""
Favorites Module - Manage user favorites
"""

import os
import sys
import json
from datetime import datetime

try:
	from Tools.Compatibility import is_python3, to_unicode
except ImportError:
	is_python3 = lambda: sys.version_info[0] >= 3
	def to_unicode(s):
		if s is None:
			return u""
		if isinstance(s, bytes):
			return s.decode('utf-8', errors='replace')
		return str(s)

try:
	from Components.Logger import log_info, log_error, log_debug
except ImportError:
	def log_info(msg): print("[INFO] {}".format(to_unicode(msg)))
	def log_error(msg): print("[ERROR] {}".format(to_unicode(msg)))
	def log_debug(msg): print("[DEBUG] {}".format(to_unicode(msg)))

try:
	from Components.ChannelManager import ChannelPackage
except ImportError:
	class ChannelPackage:
		def __init__(self, name, description="", url="", size=0, category=""):
			self.name = name
			self.description = description
			self.url = url
			self.size = size
			self.category = category
			self.is_favorite = False

class FavoritesManager:
	"""Manages user favorites for channel packages"""
	
	def __init__(self, favorites_file=None):
		"""
		Initialize favorites manager
		
		Args:
			favorites_file: Path to favorites file (default: /etc/enigma2/.channellist_favorites)
		"""
		self.favorites_file = favorites_file or "/etc/enigma2/.channellist_favorites"
		self.favorites = []  # List of (name, url, order) tuples
		self._load_favorites()
	
	def _get_default_favorites_path(self):
		"""Get default favorites path based on environment"""
		return "/etc/enigma2/.channellist_favorites"
	
	def _load_favorites(self):
		"""Load favorites from file"""
		try:
			if os.path.exists(self.favorites_file):
				with open(self.favorites_file, 'r') as f:
					content = f.read()
					if is_python3():
						content = content if isinstance(content, str) else content.decode('utf-8')
					try:
						data = json.loads(content) if is_python3() else json.loads(to_unicode(content))
						if isinstance(data, dict) and 'favorites' in data:
							self.favorites = data['favorites']
						elif isinstance(data, list):
							self.favorites = data
					except (ValueError, TypeError):
						self.favorites = []
			else:
				self.favorites = []
		except Exception as e:
			log_debug("Failed to load favorites: {}".format(str(e)))
			self.favorites = []
	
	def _save_favorites(self):
		"""Save favorites to file"""
		try:
			fav_dir = os.path.dirname(self.favorites_file)
			if fav_dir and not os.path.exists(fav_dir):
				os.makedirs(fav_dir)
			
			data = {'favorites': self.favorites, 'last_updated': datetime.now().isoformat()}
			
			with open(self.favorites_file, 'w') as f:
				if is_python3():
					f.write(json.dumps(data, ensure_ascii=False, indent=2))
				else:
					f.write(json.dumps(data, ensure_ascii=False, indent=2))
			return True
		except Exception as e:
			log_error("Failed to save favorites: {}".format(str(e)))
			return False
	
	def add_favorite(self, name, url, description="", category="", order=None):
		"""
		Add a package to favorites
		
		Args:
			name: Package name
			url: Package URL
			description: Package description
			category: Package category
			order: Position in list (None = append)
		
		Returns:
			int: New position, or -1 on error
		"""
		try:
			# Check if already in favorites
			for i, fav in enumerate(self.favorites):
				if fav.get('url') == url:
					return i  # Already in favorites
			
			# Create favorite entry
			fav = {
				'name': name,
				'url': url,
				'description': description,
				'category': category,
				'added': datetime.now().isoformat(),
				'order': order if order is not None else len(self.favorites)
			}
			
			if order is not None:
				# Insert at specific position
				if 0 <= order <= len(self.favorites):
					self.favorites.insert(order, fav)
					# Update order of other entries
					for i, f in enumerate(self.favorites):
						f['order'] = i
				else:
					self.favorites.append(fav)
					fav['order'] = len(self.favorites) - 1
			else:
				self.favorites.append(fav)
				fav['order'] = len(self.favorites) - 1
			
			self._save_favorites()
			log_debug("Added favorite: {}".format(name))
			return fav['order']
		
		except Exception as e:
			log_error("Failed to add favorite: {}".format(str(e)))
			return -1
	
	def remove_favorite(self, url):
		"""
		Remove a package from favorites
		
		Args:
			url: Package URL
		
		Returns:
			bool: True if removed
		"""
		try:
			for i, fav in enumerate(self.favorites):
				if fav.get('url') == url:
					self.favorites.pop(i)
					# Update order of remaining entries
					for j, f in enumerate(self.favorites):
						f['order'] = j
					self._save_favorites()
					log_debug("Removed favorite: {}".format(url))
					return True
			return False
		except Exception as e:
			log_error("Failed to remove favorite: {}".format(str(e)))
			return False
	
	def is_favorite(self, url):
		"""Check if URL is in favorites"""
		for fav in self.favorites:
			if fav.get('url') == url:
				return True
		return False
	
	def get_favorites(self):
		"""
		Get all favorites sorted by order
		
		Returns:
			list: Sorted list of favorites
		"""
		try:
			return sorted(self.favorites, key=lambda x: x.get('order', 0))
		except:
			return self.favorites
	
	def reorder_favorites(self, old_index, new_index):
		"""
		Reorder favorites
		
		Args:
			old_index: Current position
			new_index: New position
		
		Returns:
			bool: True if successful
		"""
		try:
			if 0 <= old_index < len(self.favorites) and 0 <= new_index < len(self.favorites):
				fav = self.favorites.pop(old_index)
				self.favorites.insert(new_index, fav)
				
				# Update all orders
				for i, f in enumerate(self.favorites):
					f['order'] = i
				
				self._save_favorites()
				return True
			return False
		except Exception as e:
			log_error("Failed to reorder favorites: {}".format(str(e)))
			return False
	
	def clear_favorites(self):
		"""Remove all favorites"""
		try:
			self.favorites = []
			self._save_favorites()
			return True
		except Exception as e:
			log_error("Failed to clear favorites: {}".format(str(e)))
			return False
	
	def get_favorite_count(self):
		"""Get count of favorites"""
		return len(self.favorites)
	
	def export_favorites(self, filepath):
		"""
		Export favorites to a JSON file
		
		Args:
			filepath: Export file path
		
		Returns:
			bool: True if successful
		"""
		try:
			with open(filepath, 'w') as f:
				json.dump({'favorites': self.favorites}, f, ensure_ascii=False, indent=2)
			return True
		except Exception as e:
			log_error("Failed to export favorites: {}".format(str(e)))
			return False
	
	def import_favorites(self, filepath):
		"""
		Import favorites from a JSON file
		
		Args:
			filepath: Import file path
		
		Returns:
			bool: True if successful
		"""
		try:
			if not os.path.exists(filepath):
				return False
			
			with open(filepath, 'r') as f:
				content = to_unicode(f.read())
				data = json.loads(content)
			
			if isinstance(data, dict) and 'favorites' in data:
				self.favorites = data['favorites']
			elif isinstance(data, list):
				self.favorites = data
			else:
				return False
			
			self._save_favorites()
			return True
		except Exception as e:
			log_error("Failed to import favorites: {}".format(str(e)))
			return False
